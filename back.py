from puzzle import KenKenPuzzle, Cage, ConstraintChecker, CellCoordinates, Optional, np

class BacktrackingSolver:

    def __init__(self):
        self.nodes_explored = 0

    def find_unassigned_cell(self, puzzle: KenKenPuzzle) -> Optional[CellCoordinates]:
        positions = np.argwhere(puzzle.grid == 0)
        return tuple(positions[0]) if positions.size > 0 else None

    def solve(self, puzzle: KenKenPuzzle) -> Optional[KenKenPuzzle]:
        self.nodes_explored = 0
        return puzzle if self.backtrack(puzzle) else None

    def backtrack(self, puzzle: KenKenPuzzle) -> bool:
        self.nodes_explored += 1
        grid = puzzle.grid

        cell = self.find_unassigned_cell(puzzle)
        if cell is None:
            return ConstraintChecker.check_all_cages(puzzle)

        r, c = cell

        cage = next((cg for cg in puzzle.cages if (r, c) in cg.cells), None)

        for val in puzzle.domain:

            grid[r, c] = val

          
            if not ConstraintChecker.issafe(puzzle,r,c):
                grid[r, c] = 0
                continue

            if cage and not cage.check_constraint(grid):
                grid[r, c] = 0
                continue

            if self.backtrack(puzzle):
                return True

            
            grid[r, c] = 0

        return False
