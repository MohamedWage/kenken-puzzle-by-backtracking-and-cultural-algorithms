import time
import tkinter as tk
from tkinter import messagebox
import random

from puzzle import KenKenPuzzle, Cage, List, Tuple, Dict, Optional, np
from back import BacktrackingSolver
from cluturalalgo import CulturalSolver

def get_random_color():
    r = lambda: random.randint(150, 255)
    return f'#{r():02X}{r():02X}{r():02X}'

class KenKenGUI:
    def __init__(self, master):
        self.master = master
        master.title("KenKen Puzzle Solver")
        master.configure(bg='#f0f0f0')

        self.N_var = tk.StringVar(value='6')
        self.algorithm_var = tk.StringVar(value='cultural')
        self.grid_size = 0
        self.grid_buttons: List[List[tk.Button]] = []
        self.current_selection: List[Tuple[int, int]] = []
        self.defined_cages: List[Cage] = []
        self.cage_colors: Dict[Tuple[int, int], str] = {}
        self.current_puzzle: Optional[KenKenPuzzle] = None 

        self.population_size_var = tk.StringVar(value='100')
        self.max_generations_var = tk.StringVar(value='1000')
        self.mutation_rate_var = tk.StringVar(value='0.1')
        self.acceptance_rate_var = tk.StringVar(value='0.1')
        self.influence_rate_var = tk.StringVar(value='0.5')
        
        self.setup_ui()

    def _add_config_input(self, parent_frame, label_text, var):
        frame = tk.Frame(parent_frame, bg='#e0e0e0')
        frame.pack(side=tk.LEFT, padx=8)
        tk.Label(frame, text=label_text, bg='#e0e0e0', font=('Arial', 8)).pack(side=tk.TOP)
        tk.Entry(frame, textvariable=var, width=8).pack(side=tk.BOTTOM)

    def setup_ui(self: 'KenKenGUI'):
        self.result_label = tk.Label(self.master, text="Press 'Create/Reset Grid' to start.", justify=tk.CENTER, font=('Arial', 11, 'bold'), bg='#f0f0f0', fg='black')
        self.result_label.pack(fill="x", padx=10, pady=5)
        
        settings_frame = tk.LabelFrame(self.master, text="Basic Settings", padx=10, pady=10, bg='#e0e0e0')
        settings_frame.pack(padx=10, pady=10, fill="x")

        tk.Label(settings_frame, text="Grid Size (N):", bg='#e0e0e0').pack(side=tk.LEFT, padx=5)
        self.N_entry = tk.Entry(settings_frame, textvariable=self.N_var, width=5)
        self.N_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(settings_frame, text="Create/Reset Grid", command=self.reset_grid, bg='#FFA500', fg='white').pack(side=tk.LEFT, padx=10)
        
        tk.Button(settings_frame, text="Generate Random Puzzle", command=self.generate_puzzle, bg='#FFC107', fg='black').pack(side=tk.LEFT, padx=10)

        tk.Label(settings_frame, text="Select Algorithm:", bg='#e0e0e0').pack(side=tk.LEFT, padx=(20, 5))
        tk.Radiobutton(settings_frame, text="Cultural Algorithm", variable=self.algorithm_var, value='cultural', bg='#e0e0e0').pack(side=tk.LEFT, padx=5)
        tk.Radiobutton(settings_frame, text="Backtracking", variable=self.algorithm_var, value='backtracking', bg='#e0e0e0').pack(side=tk.LEFT, padx=5)

        cultural_frame = tk.LabelFrame(self.master, text="Cultural Algorithm Config (for Cultural Solver)", padx=5, pady=5, bg='#e0e0e0')
        cultural_frame.pack(padx=10, pady=5, fill="x")

        self._add_config_input(cultural_frame, "Pop. Size:", self.population_size_var)
        self._add_config_input(cultural_frame, "Max Gen.:", self.max_generations_var)
        self._add_config_input(cultural_frame, "Mut. Rate (0-1):", self.mutation_rate_var)
        self._add_config_input(cultural_frame, "Acc. Rate (0-1):", self.acceptance_rate_var)
        self._add_config_input(cultural_frame, "Inf. Rate (0-1):", self.influence_rate_var)
        
        self.grid_frame = tk.Frame(self.master, bg='white', borderwidth=2, relief="sunken")
        self.grid_frame.pack(padx=10, pady=5, expand=True)
        
        cage_def_frame = tk.LabelFrame(self.master, text="Define Cages (Click cells to Select)", padx=10, pady=10, bg='#e0e0e0')
        cage_def_frame.pack(padx=10, pady=5, fill="x")
        
        cage_input_frame = tk.Frame(cage_def_frame, bg='#e0e0e0')
        cage_input_frame.pack(side=tk.LEFT, padx=10)

        tk.Label(cage_input_frame, text="Target:", bg='#e0e0e0').pack(side=tk.LEFT, padx=5)
        self.target_entry = tk.Entry(cage_input_frame, width=5)
        self.target_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(cage_input_frame, text="Operation:", bg='#e0e0e0').pack(side=tk.LEFT, padx=5)
        self.operation_var = tk.StringVar(value='+')
        op_menu = tk.OptionMenu(cage_input_frame, self.operation_var, '+', '-', '*', '/')
        op_menu.config(bg='white')
        op_menu.pack(side=tk.LEFT, padx=5)
        
        tk.Button(cage_input_frame, text="Define Cage", command=self.define_cage, bg='#007BFF', fg='white').pack(side=tk.LEFT, padx=10)
        
        tk.Button(cage_def_frame, text="Solve Puzzle", command=self.solve_puzzle, bg='#4CAF50', fg='white').pack(side=tk.RIGHT, padx=10)
        
        self.reset_grid()

    def reset_grid(self):
        try:
            N = int(self.N_var.get())
            if N < 3 or N > 9:
                messagebox.showerror("Error", "Grid size (N) must be between 3 and 9.")
                return
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid integer for the grid size.")
            return

        self.grid_size = N
        self.current_selection = []
        self.defined_cages = []
        self.cage_colors = {}
        
        btn_width = 4
        btn_height = 2
        font_size = 12
    
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.grid_buttons = []
        for r in range(N):
            row_buttons = []
            for c in range(N):
                btn = tk.Button(self.grid_frame, text="", 
                                width=btn_width, height=btn_height, 
                                command=lambda r=r, c=c: self.cell_click_select(r, c),
                                bg='white', relief='ridge', bd=3,
                                highlightbackground='black',
                                font=('Arial', font_size, 'bold')) 
                btn.grid(row=r, column=c, padx=0, pady=0, sticky="nsew")
                row_buttons.append(btn)
            self.grid_buttons.append(row_buttons)
            
        self.current_puzzle = KenKenPuzzle(N, [])
        self.result_label.config(text="Grid created. Start by defining cages or generating a random puzzle.", fg='black')

    def cell_click_select(self, r: int, c: int):
        cell_coords = (r, c)
        btn = self.grid_buttons[r][c]

        if cell_coords in self.cage_colors:
            messagebox.showinfo("Alert", "This cell is already part of a defined cage.")
            return

            
        if cell_coords in self.current_selection:
            self.current_selection.remove(cell_coords)
            btn.config(bg='white', relief='ridge', fg='black')
        else:
            self.current_selection.append(cell_coords)
            btn.config(bg='#ADD8E6', relief='raised', fg='black')
        
        self.current_selection.sort()


    def define_cage(self):
        if not self.current_selection:
            messagebox.showerror("Error", "At least one cell must be selected to form a cage.")
            return

        try:
            target = int(self.target_entry.get())
            operation = self.operation_var.get()
            
            for r, c in self.current_selection:
                if (r, c) in self.cage_colors:
                    messagebox.showerror("Error", "A selected cell is already part of a defined cage.")
                    self.current_selection = []
                    self.reset_grid() 
                    return
            
            new_cage = Cage(self.current_selection.copy(), target, operation)
            self.defined_cages.append(new_cage)
            
            cage_color = get_random_color()
            r_label, c_label = new_cage.cells[0] 
            label_text = f"{target}{operation}"
            
            for r, c in self.current_selection:
                btn = self.grid_buttons[r][c]
                btn.config(bg=cage_color, relief='raised', text="", fg='black', font=('Arial', 12))
                self.cage_colors[(r, c)] = cage_color
                
            self.grid_buttons[r_label][c_label].config(text=label_text, font=('Arial', 9, 'bold'), anchor='nw')

            self.current_selection = []
            self.target_entry.delete(0, tk.END)
            self.target_entry.insert(0, '')
            self.operation_var.set('+')
            
            self.result_label.config(text=f"Cage successfully defined. Total cages: {len(self.defined_cages)}", fg='black')
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid integer for the Target value.")

    def generate_puzzle(self):
        try:
            N = int(self.N_var.get())
            if N < 3 or N > 9:
                messagebox.showerror("Error", "Grid size (N) must be between 3 and 9.")
                return
        except ValueError:
            messagebox.showerror("Error", "Invalid grid size N.")
            return

        self.reset_grid()
        
        try:
            new_puzzle_with_solution = KenKenPuzzle.generate_random_puzzle(N)
        except AttributeError:
            messagebox.showerror("Error", "Missing Method", "KenKenPuzzle.generate_random_puzzle(N) is required in 'puzzle.py'.")
            return
            
        if not new_puzzle_with_solution or not new_puzzle_with_solution.cages:
            messagebox.showerror("Error", "Failed to generate a valid puzzle. Check puzzle.py implementation.")
            return

        self.defined_cages = new_puzzle_with_solution.cages
        
        self.current_puzzle = KenKenPuzzle(N, self.defined_cages)
        
        self.cage_colors = {}
        for cage in self.defined_cages:
            cage_color = get_random_color()
            for r, c in cage.cells:
                self.cage_colors[(r, c)] = cage_color

        self.show_solution(self.current_puzzle.grid)
        self.result_label.config(text=f"Generated a random {N}x{N} puzzle. Ready to solve.", fg='black')

    def _validate_cultural_inputs(self) -> Optional[Dict]:
        try:
            config = {}
            
            pop_size = int(self.population_size_var.get())
            if pop_size <= 0: raise ValueError("Population size must be a positive integer.")
            config['population_size'] = pop_size
            
            max_gen = int(self.max_generations_var.get())
            if max_gen <= 0: raise ValueError("Max generations must be a positive integer.")
            config['max_generations'] = max_gen

            mut_rate = float(self.mutation_rate_var.get())
            if not (0.0 <= mut_rate <= 1.0): raise ValueError("Mutation rate must be between 0.0 and 1.0.")
            config['mutation_rate'] = mut_rate

            acc_rate = float(self.acceptance_rate_var.get())
            if not (0.0 <= acc_rate <= 1.0): raise ValueError("Acceptance rate must be between 0.0 and 1.0.")
            config['acceptance_rate'] = acc_rate

            infl_rate = float(self.influence_rate_var.get())
            if not (0.0 <= infl_rate <= 1.0): raise ValueError("Influence rate must be between 0.0 and 1.0.")
            config['influence_rate'] = infl_rate

            return config
        
        except ValueError as e:
            messagebox.showerror("Configuration Error", f"Invalid Cultural Algorithm setting: {e}")
            return None

    def solve_puzzle(self):
        N = self.grid_size
        total_cells = N * N

        assigned_cells = set(self.cage_colors.keys())
        
        if len(assigned_cells) != total_cells:
            messagebox.showerror("Error", "The grid is not fully covered. Cages must be defined for every cell.")
            return
        
        if not self.current_puzzle:
             self.current_puzzle = KenKenPuzzle(N, self.defined_cages)

        try:
            problem = KenKenPuzzle(N, self.defined_cages)
            
            algorithm = self.algorithm_var.get()
            
            self.result_label.config(text=f"Starting solution using: {algorithm.upper()}...", fg='black')
            self.master.update()
            
            start_time = time.time()
            solution_grid = None
            best_partial_solution = None
            nodes_count = 0
            
            if algorithm == 'backtracking':
                solver = BacktrackingSolver()
                result = solver.solve(problem)
                solution_grid = result.grid if result else None
                nodes_count = solver.nodes_explored
                metric_name = "Nodes Explored"
            
            elif algorithm == 'cultural':
                config = self._validate_cultural_inputs()
                if config is None:
                    return

                solver = CulturalSolver(**config) 
                
                result = solver.solve(problem)
                solution_grid = result.grid if result else None
                if solver.best_individual_found:
                    best_partial_solution = solver.best_individual_found.grid
                    best_fitness = solver.best_individual_found.fitness
                nodes_count = solver.generations_count
                metric_name = "Generations Spent"
            
            end_time = time.time()
            time_taken = end_time - start_time
            
            if solution_grid is not None:
                self.show_solution(solution_grid)
                self.result_label.config(text=f"Solution found! Time: {time_taken:.4f} seconds | {metric_name}: {nodes_count}", fg='green') 
            else:
                message = f"**Failed to find a solution!** (in {time_taken:.4f} seconds)."
                
                if algorithm == 'cultural' and best_partial_solution is not None:
                    self.show_solution(best_partial_solution, partial=True)
                    message += f"\n**Displaying best partial solution (fitness: {best_fitness})**"
                else:
                    self.show_solution(np.zeros((N, N), dtype=int), partial=False) 
                    
                self.result_label.config(text=message, fg='red') 
                

        except Exception as e:
            messagebox.showerror("Unexpected Error", f"An error occurred during solving: {e}")

    def show_solution(self, grid: np.ndarray, partial: bool = False):
        N = self.grid_size
        
        font_size = 12
        
        
        for r in range(N):
            for c in range(N):
                btn = self.grid_buttons[r][c]
                val = grid[r, c]
                cell_coords = (r, c)
                cage_color = self.cage_colors.get(cell_coords, 'white') 
                
                fg_color = 'black'
                
                    
                if val != 0 and partial:
                    fg_color = '#0056b3' 
                elif val != 0 and not partial:
                    fg_color = 'blue' 
                
                display_val = str(val if val != 0 else '')
                
                constraint_text = ""
                for cage in self.defined_cages: 
                    if cell_coords == cage.cells[0]:
                        constraint_text = f"{cage.target}{cage.operation}"
                        break
                
                final_text = constraint_text
                if display_val:
                    final_text += ('\n' if final_text else '') + display_val

                btn.config(text=final_text, fg=fg_color, bg=cage_color, anchor='center')

                if constraint_text and display_val:
                    btn.config(font=('Arial', 9, 'bold'))
                    
                elif constraint_text:
                    btn.config(anchor='nw', font=('Arial', 9, 'bold'))
                    
                elif display_val:
                    btn.config(anchor='center', font=('Arial', font_size, 'bold'))

root = tk.Tk()
app = KenKenGUI(root)
root.mainloop()