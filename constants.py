# constants.py — All game-wide constants

# ── Board ──────────────────────────────────────────────────────────────────────
COLS       = 10
ROWS       = 20
CELL_SIZE  = 32          # pixels per cell
SIDEBAR_W  = 180         # width of the right-side info panel

# ── Window ─────────────────────────────────────────────────────────────────────
BOARD_W    = COLS * CELL_SIZE
BOARD_H    = ROWS * CELL_SIZE
WINDOW_W   = BOARD_W + SIDEBAR_W
WINDOW_H   = BOARD_H

# ── Timing ─────────────────────────────────────────────────────────────────────
FALL_DELAY_MS   = 500   # initial fall interval (ms)
MIN_FALL_DELAY  = 80    # fastest possible fall (ms)
LEVEL_SPEEDUP   = 40    # ms reduction per level
LOCK_DELAY_MS   = 400   # grace period before a piece locks (ms)

# ── Scoring (Nintendo Tetris system) ──────────────────────────────────────────
LINE_POINTS  = [0, 100, 300, 500, 800]   # indexed by lines cleared at once
LINES_PER_LEVEL = 10

# ── Colours ────────────────────────────────────────────────────────────────────
BG_COLOR      = "#0d0d0d"
GRID_COLOR    = "#1c1c1c"
BORDER_COLOR  = "#333333"
TEXT_COLOR    = "#e0e0e0"
GHOST_COLOR   = "#2a2a2a"
GAMEOVER_BG   = "#000000cc"

PIECE_COLORS = {
    "I": "#00cfcf",   # cyan
    "O": "#cfcf00",   # yellow
    "T": "#9f00cf",   # purple
    "S": "#00cf00",   # green
    "Z": "#cf0000",   # red
    "J": "#0000cf",   # blue
    "L": "#cf7000",   # orange
}

# ── Shapes (offsets from pivot, col/row) ───────────────────────────────────────
# Each piece is a list of (dc, dr) offsets relative to its spawn pivot.
# Spawn pivot is always (3, 0) so pieces appear near the top-centre.
SHAPES = {
    "I": [(0, 1), (1, 1), (2, 1), (3, 1)],
    "O": [(0, 0), (1, 0), (0, 1), (1, 1)],
    "T": [(1, 0), (0, 1), (1, 1), (2, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
}

# High-score file
HIGHSCORE_FILE = "highscore.txt"
