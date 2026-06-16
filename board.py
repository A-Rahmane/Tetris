# board.py — The 2-D grid: validation, locking, and line-clearing

from constants import COLS, ROWS, LINE_POINTS, LINES_PER_LEVEL


class Board:
    """
    Manages the locked-cell grid.

    The grid is a 2-D list:
        self.grid[row][col] = color_string | None

    Row 0 is the top of the board.
    """

    def __init__(self):
        self.reset()

    # ── State ─────────────────────────────────────────────────────────────────

    def reset(self):
        """Clear the entire board and reset counters."""
        self.grid          = [[None] * COLS for _ in range(ROWS)]
        self.lines_cleared = 0
        self.score         = 0
        self.level         = 1

    # ── Validation ────────────────────────────────────────────────────────────

    def is_valid(self,
                 cells: list[tuple[int, int]],
                 pivot_col: int,
                 pivot_row: int) -> bool:
        """
        Return True iff every block of a piece is inside the board
        and does not overlap a locked cell.

        Parameters
        ----------
        cells      : list of (dc, dr) offsets (relative to pivot)
        pivot_col  : proposed pivot column
        pivot_row  : proposed pivot row
        """
        for dc, dr in cells:
            col = pivot_col + dc
            row = pivot_row + dr
            if col < 0 or col >= COLS:
                return False
            if row >= ROWS:
                return False
            if row >= 0 and self.grid[row][col] is not None:
                return False
        return True

    # ── Locking ───────────────────────────────────────────────────────────────

    def lock(self, piece) -> int:
        """
        Freeze a piece into the grid, then clear any full lines.

        Returns the number of lines cleared this lock event.
        """
        for col, row in piece.absolute_cells():
            if 0 <= row < ROWS and 0 <= col < COLS:
                self.grid[row][col] = piece.color

        return self._clear_lines()

    # ── Line clearing ─────────────────────────────────────────────────────────

    def _clear_lines(self) -> int:
        """
        Remove every full row from the grid, insert empty rows at the top,
        update score and level, and return the count of lines cleared.
        """
        full_rows = [r for r in range(ROWS)
                     if all(self.grid[r][c] is not None for c in range(COLS))]

        for r in full_rows:
            del self.grid[r]
            self.grid.insert(0, [None] * COLS)

        n = len(full_rows)
        if n:
            self.score         += LINE_POINTS[n] * self.level
            self.lines_cleared += n
            self.level          = self.lines_cleared // LINES_PER_LEVEL + 1

        return n

    # ── Overflow detection ────────────────────────────────────────────────────

    def is_topped_out(self) -> bool:
        """Return True if any cell in the top two rows is occupied."""
        return any(self.grid[r][c] is not None
                   for r in range(2) for c in range(COLS))

    # ── Debug helper ──────────────────────────────────────────────────────────

    def __repr__(self) -> str:
        lines = []
        for row in self.grid:
            lines.append("".join("█" if c else "·" for c in row))
        return "\n".join(lines)
    