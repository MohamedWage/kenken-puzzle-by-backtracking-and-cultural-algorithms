from typing import List, Tuple, Set,Dict,Optional
import numpy as np
import random 

CellCoordinates = Tuple[int, int]
OperationType = str

class Cage:
    
    def __init__(self, cells: List[CellCoordinates], target: int, operation: OperationType):
        self.cells = cells
        self.target = target
        self.operation = operation
        
    

    def check_constraint(self, grid: np.ndarray) -> bool:
        N = grid.shape[0]
        values = [int(grid[r, c]) for r, c in self.cells if grid[r, c] != 0]
        if not values:
            return True

        filled = len(values)
        total_cells = len(self.cells)
        empty_count = total_cells - filled

        if empty_count > 0:
            return True
       


        if self.operation == '+':
            return sum(values) == self.target

        elif self.operation == '*':
            prod = 1
            for v in values:
                prod *= v
            return prod == self.target

        elif self.operation == '-' and total_cells == 2:
            return abs(values[0] - values[1]) == self.target

        elif self.operation == '/' and total_cells == 2:
            a, b = values
            mx, mn = (a, b) if a >= b else (b, a)
            return (mn != 0) and (mx % mn == 0) and (mx // mn == self.target)

        return False


class KenKenPuzzle:
    def __init__(self, N: int, cages: List[Cage]):
        self.N = N
        self.cages = cages
        self.grid: np.ndarray = np.zeros((N, N), dtype=int)
        self.domain: Set[int] = set(range(1, N + 1))

    @staticmethod
    def _generate_latin_square(N: int) -> np.ndarray:
        grid = np.zeros((N, N), dtype=int)
        if N == 0: return grid
        
        grid[0, :] = np.random.permutation(np.arange(1, N + 1))
        
        def is_valid_placement(r, c, val, current_grid):
            if val in current_grid[:r, c]:
                return False
            return True
        
        def solve_latin_square(r, c):
            if r == N:
                return True
            
            next_r, next_c = (r, c + 1)
            if next_c == N:
                next_r, next_c = r + 1, 0
            
            if grid[r, c] != 0:
                return solve_latin_square(next_r, next_c)
            
            values_to_try = np.random.permutation(np.arange(1, N + 1))
            for val in values_to_try:
                if val not in grid[r, :c] and is_valid_placement(r, c, val, grid):
                    grid[r, c] = val
                    if solve_latin_square(next_r, next_c):
                        return True
            
            grid[r, c] = 0
            return False

        if N > 1:
            solve_latin_square(1, 0)
        elif N == 1:
            grid[0, 0] = 1

        return grid

    @staticmethod
    def generate_random_puzzle(N: int) -> 'KenKenPuzzle':
   
        
        solution_grid = KenKenPuzzle._generate_latin_square(N)
        
        cages: List[Cage] = []
        cells_covered: Set[Tuple[int, int]] = set()
        
        small_cage_operations = ['+','-', '*', '/'] 
        
        for r in range(N):
            for c in range(N):
                if (r, c) in cells_covered:
                    continue
                
                potential_cages: List[List[Tuple[int, int]]] = [
                    [(r, c)] 
                ]
                
              
                if c + 1 < N and (r, c + 1) not in cells_covered:
                    potential_cages.append([(r, c), (r, c + 1)])
               
                if r + 1 < N and (r + 1, c) not in cells_covered:
                    potential_cages.append([(r, c), (r + 1, c)])
                
               
                weights = [1] * len(potential_cages)
                if len(weights) > 1: weights[1] *= 2 
                if len(weights) > 2: weights[2] *= 2 

                chosen_cells = random.choices(potential_cages, weights=weights, k=1)[0]
                
                target = 0
                operation = '+'
                
                if len(chosen_cells) == 1:
                    operation = '+'
                    target = solution_grid[r, c]
                    
                elif len(chosen_cells) == 2:
                    v1 = solution_grid[chosen_cells[0]]
                    v2 = solution_grid[chosen_cells[1]]
                    
                    operation = random.choice(small_cage_operations)
                    
                    if operation == '+':
                        target = v1 + v2
                    elif operation == '*':
                        target = v1 * v2
                    elif operation == '-':
                        target = abs(v1 - v2)
                    elif operation == '/':
                        mx, mn = max(v1, v2), min(v1, v2)
                        if mn != 0 and mx % mn == 0:
                            target = mx // mn
                        else:
                            operation = '+'
                            target = v1 + v2
                
                new_cage = Cage(chosen_cells, target, operation)
                cages.append(new_cage)
                
                for cell in chosen_cells:
                    cells_covered.add(cell)

        puzzle = KenKenPuzzle(N, cages)
        puzzle.grid = solution_grid 
        
        return puzzle

    def display_grid(self):
        print(self.grid)


class ConstraintChecker:
    @staticmethod
    def issafe(puzzle: KenKenPuzzle, r: int, c: int) -> bool:
        
        val = int(puzzle.grid[r, c])
        if val == 0:
            return True
        if np.count_nonzero(puzzle.grid[r, :] == val) > 1 or np.count_nonzero(puzzle.grid[:, c] == val) > 1:
            return False
        return True

    @staticmethod
    def check_all_cages(puzzle: KenKenPuzzle) -> bool:
        for cage in puzzle.cages:
            if not cage.check_constraint(puzzle.grid):
                return False
        return True
    