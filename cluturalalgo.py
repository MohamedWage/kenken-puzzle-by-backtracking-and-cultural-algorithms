import random
import numpy as np
from puzzle import KenKenPuzzle, List, Optional

class Individual:

    def __init__(self, N: int, initial_state: np.ndarray):
        self.N = N
        self.grid: np.ndarray = self._initialize_grid(N, initial_state) 
        self.fitness: float = float('inf')
    
    def _initialize_grid(self, N: int, initial_state: np.ndarray) -> np.ndarray:
        new_grid = np.zeros((N, N), dtype=int)
        for r in range(N):
            available_values = list(range(1, N + 1))
            row_values = []
            
            for c in range(N):
                if initial_state[r, c] != 0:
                    val = initial_state[r, c]
                    row_values.append(val)
                    if val in available_values:
                        available_values.remove(val)
                else:
                    row_values.append(0)
            
            random.shuffle(available_values)
            temp_idx = 0
            for c in range(N):
                if row_values[c] == 0:
                    row_values[c] = available_values[temp_idx]
                    temp_idx += 1
            
            new_grid[r, :] = row_values
            
        return new_grid

class BeliefSpace:
    def __init__(self):
        self.best_solution_grid: Optional[np.ndarray] = None 
        self.best_fitness: float = float('inf') 

    def update_belief(self, individuals: List['Individual'], problem: KenKenPuzzle,acceptance_rate: float):
        num_accepted = max(1, int(len(individuals) * acceptance_rate))
        sorted_individuals = sorted(individuals, key=lambda x: x.fitness)
        for i in range(num_accepted):
            individual = sorted_individuals[i]
            if individual.fitness < self.best_fitness:
                self.best_fitness = individual.fitness
                self.best_solution_grid = individual.grid.copy() 
                
    def influence(self, individual: 'Individual', problem: KenKenPuzzle,influence_rate: float):
        if self.best_solution_grid is not None:
            N = individual.N
            
            if random.random() < influence_rate:
                r, c = random.randint(0, N - 1), random.randint(0, N - 1)
                
                if problem.grid[r, c] != 0:
                    return

                new_val = self.best_solution_grid[r, c]
                
                if individual.grid[r, c] != new_val:
                    try:
                        c_swap = np.where(individual.grid[r, :] == new_val)[0][0]
                        if problem.grid[r, c_swap] == 0:
                            individual.grid[r, [c, c_swap]] = individual.grid[r, [c_swap, c]]
                    except IndexError:
                        pass


class CulturalSolver:
    def __init__(self, population_size=100, max_generations=1000, mutation_rate=0.1, acceptance_rate=0.1, influence_rate=0.5):
        self.population_size = population_size
        self.max_generations = max_generations
        self.mutation_rate = mutation_rate
        self.acceptance_rate = acceptance_rate
        self.influence_rate = influence_rate
        self.generations_count = 0
        self.best_individual_found: Optional[Individual] = None

    def evaluate_fitness(self, individual: 'Individual', problem: KenKenPuzzle) -> float:
        cage_conflicts = 0
        N = individual.N
        grid = individual.grid
        
        for constraint in problem.cages:
            if not constraint.check_constraint(grid):
                cage_conflicts += 1
                
        column_conflicts_count = 0
        for c in range(N):
            column_values = grid[:, c] 
            unique_count = len(np.unique(column_values))
            if unique_count != N:
                column_conflicts_count += N - unique_count
                
        total_fitness = (cage_conflicts * 1) + (column_conflicts_count * N) 
        return total_fitness
    
    def solve(self, problem: KenKenPuzzle) -> Optional['Individual']:
        N = problem.N
        population = [Individual(N, problem.grid) for _ in range(self.population_size)]
        belief_space = BeliefSpace()
        
        for individual in population:
            individual.fitness = self.evaluate_fitness(individual, problem)
        self.best_individual_found = min(population, key=lambda x: x.fitness)

        for gen in range(self.max_generations):
            self.generations_count = gen + 1 

            for individual in population:
                individual.fitness = self.evaluate_fitness(individual, problem)
            
            best_individual = min(population, key=lambda x: x.fitness)
            if best_individual.fitness < self.best_individual_found.fitness:
                self.best_individual_found = best_individual
                
            if best_individual.fitness == 0:
                return best_individual 

            belief_space.update_belief(population, problem,self.acceptance_rate)
            
            
            new_population = [self.best_individual_found] 

            for i in range(self.population_size - 1):
                parent1 = random.choice(population)
                parent2 = random.choice(population)
                
                child = Individual(N, problem.grid)
                for r in range(N):
                    source = random.choice([parent1.grid[r, :], parent2.grid[r, :]])
                    child.grid[r, :] = source.copy()
                
                belief_space.influence(child, problem,self.influence_rate)
                if random.random() < self.mutation_rate:
                    r_mut = random.randint(0, N - 1)
                
                    mutable_indices = [c for c in range(N) if problem.grid[r_mut, c] == 0]
                
                    if len(mutable_indices) >= 2:
                        c1, c2 = random.sample(mutable_indices, 2)
                        child.grid[r_mut, [c1, c2]] = child.grid[r_mut, [c2, c1]]
                

                new_population.append(child)
            
            population = new_population

        return None