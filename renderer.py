# renderer.py — All Tkinter drawing: board, pieces, sidebar, overlays

import tkinter as tk
from constants import (
    COLS, ROWS, CELL_SIZE, SIDEBAR_W,
    BOARD_W, BOARD_H, WINDOW_W, WINDOW_H,
    BG_COLOR, GRID_COLOR, BORDER_COLOR,
    TEXT_COLOR, GHOST_COLOR, PIECE_COLORS
)
from game import GameState


class Renderer:
    """
    Owns the Tk window, Canvas, and all drawing logic.

    The Renderer knows about the Game (reads its state to draw),
    but the Game does NOT import the Renderer — the dependency flows
    one way only:  Renderer → Game.

    Key bindings are also registered here so that all UI concerns live
    in one place.
    """

    def __init__(self, root: tk.Tk, game):
        self._root = root
        self._game = game

        self._root.title("Tetris")
        self._root.resizable(False, False)
        self._root.configure(bg=BG_COLOR)

        # ── Main canvas (board + sidebar) ────────────────────────────────────
        self._canvas = tk.Canvas(
            self._root,
            width=WINDOW_W,
            height=WINDOW_H,
            bg=BG_COLOR,
            highlightthickness=0
        )
        self._canvas.pack()

        # ── Key bindings ──────────────────────────────────────────────────────
        self._root.bind("<KeyPress>", self._on_key)
        self._root.focus_set()

        # Tell the game to call render() whenever it changes state
        game.set_redraw_callback(self.render)

        # Draw the initial start screen
        self.render()

    # ── Public entry point ────────────────────────────────────────────────────

    def render(self):
        """Clear the canvas and repaint everything."""
        self._canvas.delete("all")
        self._draw_board_background()
        self._draw_locked_cells()

        g = self._game
        if g.state == GameState.PLAYING:
            self._draw_ghost()
            self._draw_piece(g.piece)
        elif g.state in (GameState.GAMEOVER, GameState.PAUSED):
            self._draw_ghost()
            self._draw_piece(g.piece)
            self._draw_overlay()

        self._draw_grid_lines()
        self._draw_border()
        self._draw_sidebar()

        if g.state == GameState.START:
            self._draw_start_screen()

    # ── Board ─────────────────────────────────────────────────────────────────

    def _draw_board_background(self):
        self._canvas.create_rectangle(
            0, 0, BOARD_W, BOARD_H,
            fill=BG_COLOR, outline=""
        )

    def _draw_grid_lines(self):
        for c in range(COLS + 1):
            x = c * CELL_SIZE
            self._canvas.create_line(
                x, 0, x, BOARD_H, fill=GRID_COLOR, width=1
            )
        for r in range(ROWS + 1):
            y = r * CELL_SIZE
            self._canvas.create_line(
                0, y, BOARD_W, y, fill=GRID_COLOR, width=1
            )

    def _draw_border(self):
        self._canvas.create_rectangle(
            0, 0, BOARD_W, BOARD_H,
            outline=BORDER_COLOR, width=2
        )

    def _draw_locked_cells(self):
        for r in range(ROWS):
            for c in range(COLS):
                color = self._game.board.grid[r][c]
                if color:
                    self._draw_cell(c, r, color)

    # ── Pieces ────────────────────────────────────────────────────────────────

    def _draw_piece(self, piece):
        if piece is None:
            return
        for col, row in piece.absolute_cells():
            if row >= 0:
                self._draw_cell(col, row, piece.color)

    def _draw_ghost(self):
        """Draw the ghost (shadow) piece in a faint colour."""
        piece = self._game.piece
        if piece is None:
            return
        ghost = piece.ghost(self._game.board)
        for col, row in ghost.absolute_cells():
            if row >= 0:
                self._draw_cell(col, row, GHOST_COLOR, outline=piece.color)

    def _draw_cell(self, col: int, row: int, fill: str, outline: str = ""):
        """Draw a single filled cell at board position (col, row)."""
        x1 = col * CELL_SIZE + 1
        y1 = row * CELL_SIZE + 1
        x2 = x1 + CELL_SIZE - 2
        y2 = y1 + CELL_SIZE - 2
        # Outer rectangle (block body)
        self._canvas.create_rectangle(
            x1, y1, x2, y2,
            fill=fill,
            outline=outline or fill,
            width=1
        )
        # Inner highlight (top-left bevel) for depth
        if fill not in (BG_COLOR, GHOST_COLOR):
            self._canvas.create_rectangle(
                x1 + 2, y1 + 2, x2 - 3, y2 - 3,
                fill="", outline=_lighten(fill), width=1
            )

    # ── Sidebar ───────────────────────────────────────────────────────────────

    def _draw_sidebar(self):
        sx = BOARD_W + 10         # sidebar left edge with padding
        b  = self._game.board
        g  = self._game

        # Background
        self._canvas.create_rectangle(
            BOARD_W, 0, WINDOW_W, WINDOW_H,
            fill="#111111", outline=BORDER_COLOR
        )

        y = 20
        y = self._sidebar_label(sx, y, "SCORE")
        y = self._sidebar_value(sx, y, str(b.score))
        y += 6

        y = self._sidebar_label(sx, y, "HIGH SCORE")
        y = self._sidebar_value(sx, y, str(g.high_score))
        y += 6

        y = self._sidebar_label(sx, y, "LEVEL")
        y = self._sidebar_value(sx, y, str(b.level))
        y += 6

        y = self._sidebar_label(sx, y, "LINES")
        y = self._sidebar_value(sx, y, str(b.lines_cleared))
        y += 16

        y = self._sidebar_label(sx, y, "NEXT")
        y += 10
        self._draw_next_piece(sx, y)
        y += CELL_SIZE * 3 + 20

        # Controls hint
        controls = [
            ("← →",  "Move"),
            ("↑",     "Rotate CW"),
            ("Z",     "Rotate CCW"),
            ("↓",     "Soft Drop"),
            ("SPACE", "Hard Drop"),
            ("P",     "Pause"),
            ("R",     "Restart"),
        ]
        self._sidebar_label(sx, y, "CONTROLS")
        y += 20
        for key, action in controls:
            self._canvas.create_text(
                sx, y,
                text=f"{key:<6} {action}",
                fill="#666666",
                font=("Courier", 8),
                anchor="nw"
            )
            y += 14

    def _sidebar_label(self, x: int, y: int, text: str) -> int:
        self._canvas.create_text(
            x, y, text=text,
            fill="#888888", font=("Courier", 9, "bold"),
            anchor="nw"
        )
        return y + 16

    def _sidebar_value(self, x: int, y: int, text: str) -> int:
        self._canvas.create_text(
            x, y, text=text,
            fill=TEXT_COLOR, font=("Courier", 14, "bold"),
            anchor="nw"
        )
        return y + 20

    def _draw_next_piece(self, sx: int, y: int):
        """Draw the next piece preview in the sidebar (3×3 mini-grid)."""
        piece = self._game.next_piece
        if piece is None:
            return
        size = CELL_SIZE - 4
        for dc, dr in piece.cells:
            x1 = sx + dc * size
            y1 = y  + dr * size
            self._canvas.create_rectangle(
                x1, y1, x1 + size - 1, y1 + size - 1,
                fill=piece.color, outline=_lighten(piece.color)
            )

    # ── Overlays ──────────────────────────────────────────────────────────────

    def _draw_overlay(self):
        g = self._game
        # Semi-transparent dark rectangle
        self._canvas.create_rectangle(
            0, 0, BOARD_W, BOARD_H,
            fill="#000000", stipple="gray50", outline=""
        )
        cx = BOARD_W // 2

        if g.state == GameState.GAMEOVER:
            self._canvas.create_text(
                cx, BOARD_H // 2 - 40,
                text="GAME OVER",
                fill="#ff4444",
                font=("Courier", 22, "bold")
            )
            self._canvas.create_text(
                cx, BOARD_H // 2 + 0,
                text=f"Score: {g.board.score}",
                fill=TEXT_COLOR,
                font=("Courier", 13)
            )
            self._canvas.create_text(
                cx, BOARD_H // 2 + 30,
                text="Press R to restart",
                fill="#aaaaaa",
                font=("Courier", 11)
            )

        elif g.state == GameState.PAUSED:
            self._canvas.create_text(
                cx, BOARD_H // 2 - 20,
                text="PAUSED",
                fill="#ffcc00",
                font=("Courier", 22, "bold")
            )
            self._canvas.create_text(
                cx, BOARD_H // 2 + 20,
                text="Press P to continue",
                fill="#aaaaaa",
                font=("Courier", 11)
            )

    def _draw_start_screen(self):
        cx = BOARD_W // 2
        # Dim the board
        self._canvas.create_rectangle(
            0, 0, BOARD_W, BOARD_H,
            fill="#000000", stipple="gray75", outline=""
        )
        # Title
        self._canvas.create_text(
            cx, BOARD_H // 2 - 60,
            text="TETRIS",
            fill="#00cfcf",
            font=("Courier", 32, "bold")
        )
        self._canvas.create_text(
            cx, BOARD_H // 2,
            text="Press SPACE to start",
            fill=TEXT_COLOR,
            font=("Courier", 13)
        )

    # ── Key bindings ──────────────────────────────────────────────────────────

    def _on_key(self, event: tk.Event):
        g  = self._game
        ks = event.keysym.lower()

        # Global keys (work in any state)
        if ks == "r":
            g.start()
            return
        if ks == "p":
            g.toggle_pause()
            return

        # Start-screen only
        if g.state == GameState.START and ks == "space":
            g.start()
            return

        # Playing only
        if g.state != GameState.PLAYING:
            return

        if ks == "left":
            g.move_left()
        elif ks == "right":
            g.move_right()
        elif ks == "down":
            g.soft_drop()
        elif ks == "up":
            g.rotate_cw()
        elif ks == "z":
            g.rotate_ccw()
        elif ks == "space":
            g.hard_drop()


# ── Colour helper ─────────────────────────────────────────────────────────────

def _lighten(hex_color: str, factor: float = 1.5) -> str:
    """Return a lighter version of a hex colour string for bevel highlights."""
    hex_color = hex_color.lstrip("#")
    r = min(255, int(int(hex_color[0:2], 16) * factor))
    g = min(255, int(int(hex_color[2:4], 16) * factor))
    b = min(255, int(int(hex_color[4:6], 16) * factor))
    return f"#{r:02x}{g:02x}{b:02x}"