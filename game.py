# game.py — Game state machine: spawning, falling, input, scoring

from constants import (
    COLS, ROWS, FALL_DELAY_MS, MIN_FALL_DELAY,
    LEVEL_SPEEDUP, LOCK_DELAY_MS, HIGHSCORE_FILE
)
from board import Board
from tetromino import Tetromino


class GameState:
    """
    Possible states the game can be in.
    The Game class uses these to decide what to update / draw.
    """
    START    = "start"
    PLAYING  = "playing"
    PAUSED   = "paused"
    GAMEOVER = "gameover"


class Game:
    """
    Central game controller.

    Responsibilities
    ----------------
    - Own the Board and current / next Tetromino
    - Drive the fall loop via a scheduled callback
    - Apply player input (validated before state mutation)
    - Track score, level, high score
    - Manage game-state transitions (start → playing → gameover → restart)

    The Tkinter root is injected so the Game can schedule `root.after()` calls
    without importing tk itself.
    """

    def __init__(self, root):
        self._root       = root
        self.board       = Board()
        self.state       = GameState.START
        self.piece       = None
        self.next_piece  = Tetromino()
        self.high_score  = self._load_high_score()
        self._after_id   = None    # handle returned by root.after()
        self._lock_id    = None    # handle for the lock-delay timer
        self._on_redraw  = None    # callback → Renderer.render()

    # ── Public API ────────────────────────────────────────────────────────────

    def set_redraw_callback(self, fn):
        """Register the function to call whenever the visual state changes."""
        self._on_redraw = fn

    def start(self):
        """Transition from START or GAMEOVER → PLAYING."""
        self.board.reset()
        self.piece      = self._pop_next()
        self.next_piece = Tetromino()
        self.state      = GameState.PLAYING
        self._schedule_fall()
        self._redraw()

    def toggle_pause(self):
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
            self._cancel_fall()
        elif self.state == GameState.PAUSED:
            self.state = GameState.PLAYING
            self._schedule_fall()
        self._redraw()

    # ── Input handlers (called by Renderer key bindings) ─────────────────────

    def move_left(self):
        self._try_move(-1, 0)

    def move_right(self):
        self._try_move(1, 0)

    def soft_drop(self):
        """Move down one row; award 1 point per cell dropped."""
        if self._try_move(0, 1):
            self.board.score += 1
            self._redraw()

    def hard_drop(self):
        """Instantly drop piece to the lowest valid position."""
        if self.state != GameState.PLAYING or self.piece is None:
            return
        dropped = 0
        while self.board.is_valid(self.piece.cells, self.piece.col, self.piece.row + 1):
            self.piece.row += 1
            dropped += 1
        self.board.score += dropped * 2   # hard-drop bonus
        self._lock_piece()

    def rotate_cw(self):
        self._try_rotate(clockwise=True)

    def rotate_ccw(self):
        self._try_rotate(clockwise=False)

    # ── Fall loop ─────────────────────────────────────────────────────────────

    def _fall_tick(self):
        """Called by root.after() every FALL_DELAY_MS milliseconds."""
        if self.state != GameState.PLAYING:
            return
        if self.board.is_valid(self.piece.cells, self.piece.col, self.piece.row + 1):
            self.piece.row += 1
            self._redraw()
            self._schedule_fall()
        else:
            # Piece has landed — start the lock-delay grace period
            self._start_lock_delay()

    def _schedule_fall(self):
        self._cancel_fall()
        delay = max(MIN_FALL_DELAY,
                    FALL_DELAY_MS - (self.board.level - 1) * LEVEL_SPEEDUP)
        self._after_id = self._root.after(delay, self._fall_tick)

    def _cancel_fall(self):
        if self._after_id is not None:
            self._root.after_cancel(self._after_id)
            self._after_id = None

    # ── Lock-delay logic ──────────────────────────────────────────────────────

    def _start_lock_delay(self):
        """
        Give the player LOCK_DELAY_MS ms to slide/rotate before locking.
        Any valid horizontal move or rotation resets this timer.
        """
        self._cancel_lock()
        self._lock_id = self._root.after(LOCK_DELAY_MS, self._lock_piece)

    def _cancel_lock(self):
        if self._lock_id is not None:
            self._root.after_cancel(self._lock_id)
            self._lock_id = None

    def _lock_piece(self):
        """Freeze the current piece, clear lines, spawn next."""
        self._cancel_fall()
        self._cancel_lock()

        self.board.lock(self.piece)

        if self.board.is_topped_out():
            self._game_over()
            return

        self.piece      = self._pop_next()
        self.next_piece = Tetromino()
        self._redraw()
        self._schedule_fall()

    # ── Movement helpers ──────────────────────────────────────────────────────

    def _try_move(self, dcol: int, drow: int) -> bool:
        if self.state != GameState.PLAYING or self.piece is None:
            return False
        candidate = self.piece.moved(dcol, drow)
        if self.board.is_valid(candidate.cells, candidate.col, candidate.row):
            self.piece = candidate
            # If piece is resting on something, reset lock delay
            if not self.board.is_valid(self.piece.cells, self.piece.col, self.piece.row + 1):
                self._start_lock_delay()
            self._redraw()
            return True
        return False

    def _try_rotate(self, clockwise: bool):
        if self.state != GameState.PLAYING or self.piece is None:
            return
        candidate = (self.piece.rotated_cw() if clockwise
                     else self.piece.rotated_ccw())

        # Basic attempt
        if self.board.is_valid(candidate.cells, candidate.col, candidate.row):
            self.piece = candidate
        else:
            # Wall-kick: try shifting 1 or 2 columns left/right
            for shift in (1, -1, 2, -2):
                kicked = candidate.moved(shift, 0)
                if self.board.is_valid(kicked.cells, kicked.col, kicked.row):
                    self.piece = kicked
                    break
            else:
                return   # rotation not possible at all

        # Reset lock delay after rotation (piece may have landed)
        if not self.board.is_valid(self.piece.cells, self.piece.col, self.piece.row + 1):
            self._start_lock_delay()
        self._redraw()

    # ── State transitions ─────────────────────────────────────────────────────

    def _game_over(self):
        self.state = GameState.GAMEOVER
        if self.board.score > self.high_score:
            self.high_score = self.board.score
            self._save_high_score()
        self._redraw()

    # ── Piece queue ───────────────────────────────────────────────────────────

    def _pop_next(self) -> Tetromino:
        """Return the pre-generated next piece and generate a new one."""
        piece           = self.next_piece
        self.next_piece = Tetromino()
        return piece

    # ── High score persistence ────────────────────────────────────────────────

    def _load_high_score(self) -> int:
        try:
            with open(HIGHSCORE_FILE) as f:
                return int(f.read().strip())
        except (FileNotFoundError, ValueError):
            return 0

    def _save_high_score(self):
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(self.high_score))

    # ── Internal ──────────────────────────────────────────────────────────────

    def _redraw(self):
        if self._on_redraw:
            self._on_redraw()
