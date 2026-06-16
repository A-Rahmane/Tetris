# tetromino.py — Tetromino data, movement, and rotation logic

import random
import copy
from constants import SHAPES, PIECE_COLORS


class Tetromino:
    """
    Represents a single falling tetromino piece.

    Attributes
    ----------
    kind   : str        — one of "I", "O", "T", "S", "Z", "J", "L"
    cells  : list[tuple[int,int]]  — (dc, dr) offsets from the pivot
    col    : int        — pivot column on the board
    row    : int        — pivot row on the board
    color  : str        — hex colour string
    """

    def __init__(self, kind: str | None = None):
        self.kind  = kind or random.choice(list(SHAPES.keys()))
        # Deep-copy so rotations don't mutate the constant
        self.cells = copy.deepcopy(SHAPES[self.kind])
        self.col   = 3      # spawn near top-centre
        self.row   = 0
        self.color = PIECE_COLORS[self.kind]

    # ── Coordinate helpers ────────────────────────────────────────────────────

    def absolute_cells(self) -> list[tuple[int, int]]:
        """Return board-space (col, row) for every block in this piece."""
        return [(self.col + dc, self.row + dr) for dc, dr in self.cells]

    # ── Movement ──────────────────────────────────────────────────────────────

    def moved(self, dcol: int, drow: int) -> "Tetromino":
        """Return a copy of this piece shifted by (dcol, drow)."""
        clone = self._clone()
        clone.col += dcol
        clone.row += drow
        return clone

    # ── Rotation ─────────────────────────────────────────────────────────────

    def rotated_cw(self) -> "Tetromino":
        """
        Return a copy of this piece rotated 90° clockwise.

        Classic 2-D rotation formula:
            new_dc =  old_dr
            new_dr = -old_dc
        After rotation we normalise so the minimum offset is zero,
        keeping the piece inside the grid.
        """
        if self.kind == "O":
            return self._clone()   # square never needs to rotate

        rotated_cells = [(dr, -dc) for dc, dr in self.cells]
        normalised    = _normalise(rotated_cells)

        clone       = self._clone()
        clone.cells = normalised
        return clone

    def rotated_ccw(self) -> "Tetromino":
        """Return a copy rotated 90° counter-clockwise."""
        if self.kind == "O":
            return self._clone()

        rotated_cells = [(-dr, dc) for dc, dr in self.cells]
        normalised    = _normalise(rotated_cells)

        clone       = self._clone()
        clone.cells = normalised
        return clone

    # ── Ghost piece ───────────────────────────────────────────────────────────

    def ghost(self, board) -> "Tetromino":
        """
        Return a copy of this piece dropped as far as possible —
        used to draw the ghost / shadow.
        """
        g = self._clone()
        while board.is_valid(g.cells, g.col, g.row + 1):
            g.row += 1
        return g

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _clone(self) -> "Tetromino":
        clone        = Tetromino.__new__(Tetromino)
        clone.kind   = self.kind
        clone.cells  = copy.deepcopy(self.cells)
        clone.col    = self.col
        clone.row    = self.row
        clone.color  = self.color
        return clone

    def __repr__(self) -> str:
        return f"Tetromino(kind={self.kind!r}, col={self.col}, row={self.row})"


# ── Module-level helpers ───────────────────────────────────────────────────────

def _normalise(cells: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Shift cells so the minimum dc and dr are both 0."""
    min_dc = min(dc for dc, dr in cells)
    min_dr = min(dr for dc, dr in cells)
    return [(dc - min_dc, dr - min_dr) for dc, dr in cells]
