import tkinter as tk
from tkinter import messagebox

class MathDemoStudio:
    def __init__(self, root):
        self.root = root
        self.root.title("Math Demo Studio - Grade 9 Coordinate Geometry")
        self.root.geometry("800x700")

        # Canvas dimensions
        self.canvas_width = 600
        self.canvas_height = 400
        self.origin_x = self.canvas_width // 2
        self.origin_y = self.canvas_height // 2

        # Scale (pixels per unit)
        self.scale = 10  # Default scale

        # Lines data structure: list of line objects
        # Each line: {points: [(x1,y1), (x2,y2)], point_ids: [(id1, text_id1), (id2, text_id2)], line_id: canvas_id, selected: bool}
        self.lines = []
        self.selected_line_index = None
        self.dragging_point = None  # (line_index, point_index)
        self.dragging_line = None  # line_index
        self.drag_start = None
        self.grid_snap_enabled = False

        # Create GUI elements
        self.create_widgets()

        # Draw initial coordinate plane
        self.draw_coordinate_plane()

    def create_widgets(self):
        # Frame for controls
        control_frame = tk.Frame(self.root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        # Buttons
        tk.Button(control_frame, text="Clear Canvas", command=self.clear_canvas).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Erase Selected", command=self.erase_selected).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Erase Last Point", command=self.erase_last_point).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Toggle Grid Snap", command=self.toggle_grid_snap).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Show Equation", command=self.show_equation).pack(side=tk.LEFT, padx=5)
        tk.Button(control_frame, text="Help", command=self.show_help).pack(side=tk.LEFT, padx=5)

        # Equation display on the right
        tk.Label(control_frame, text="Current Equation:").pack(side=tk.RIGHT, padx=5)
        self.equation_display = tk.Label(control_frame, text="N/A", fg="green", font=("Arial", 12, "bold"))
        self.equation_display.pack(side=tk.RIGHT, padx=5)

        # Canvas
        self.canvas = tk.Canvas(self.root, width=self.canvas_width, height=self.canvas_height, bg="white")
        self.canvas.pack(side=tk.TOP, pady=10)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)

        # Results frame
        results_frame = tk.Frame(self.root)
        results_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        # Labels for displaying calculations
        tk.Label(results_frame, text="Slope (m):").grid(row=0, column=0, sticky="w")
        self.slope_label = tk.Label(results_frame, text="N/A", fg="blue")
        self.slope_label.grid(row=0, column=1, sticky="w")

        tk.Label(results_frame, text="Y-Intercept (b):").grid(row=1, column=0, sticky="w")
        self.y_intercept_label = tk.Label(results_frame, text="N/A", fg="blue")
        self.y_intercept_label.grid(row=1, column=1, sticky="w")

        tk.Label(results_frame, text="X-Intercept:").grid(row=2, column=0, sticky="w")
        self.x_intercept_label = tk.Label(results_frame, text="N/A", fg="blue")
        self.x_intercept_label.grid(row=2, column=1, sticky="w")

        tk.Label(results_frame, text="Distance:").grid(row=3, column=0, sticky="w")
        self.distance_label = tk.Label(results_frame, text="N/A", fg="blue")
        self.distance_label.grid(row=3, column=1, sticky="w")

        # Manual input frame
        input_frame = tk.Frame(self.root)
        input_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        tk.Label(input_frame, text="Point 1 (x,y):").grid(row=0, column=0)
        self.point1_entry = tk.Entry(input_frame, width=10)
        self.point1_entry.grid(row=0, column=1)

        tk.Label(input_frame, text="Point 2 (x,y):").grid(row=1, column=0)
        self.point2_entry = tk.Entry(input_frame, width=10)
        self.point2_entry.grid(row=1, column=1)

        tk.Button(input_frame, text="Draw Line", command=self.draw_line_from_input).grid(row=0, column=2, rowspan=2, padx=5)

        # Scale control
        tk.Label(input_frame, text="Scale (10-50):").grid(row=0, column=3, padx=(20, 5))
        self.scale_entry = tk.Entry(input_frame, width=5)
        self.scale_entry.grid(row=0, column=4)
        self.scale_entry.insert(0, str(self.scale))
        tk.Button(input_frame, text="Set Scale", command=self.set_scale).grid(row=0, column=5, padx=5)

        # Equation input frame
        equation_frame = tk.Frame(self.root)
        equation_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        tk.Label(equation_frame, text="Equation (y = mx + b):").grid(row=0, column=0)
        self.equation_entry = tk.Entry(equation_frame, width=15)
        self.equation_entry.grid(row=0, column=1)
        self.equation_entry.insert(0, "y = 2x + 1")  # Example

        tk.Button(equation_frame, text="Draw from Equation", command=self.draw_line_from_equation).grid(row=0, column=2, padx=5)

    def draw_coordinate_plane(self):
        # Draw grid
        for i in range(-10, 11):
            # Vertical lines
            x = self.origin_x + i * 30
            self.canvas.create_line(x, 0, x, self.canvas_height, fill="lightgray", width=1)
            if i != 0:
                self.canvas.create_text(x, self.origin_y + 15, text=str(i), font=("Arial", 8))

            # Horizontal lines
            y = self.origin_y - i * 30
            self.canvas.create_line(0, y, self.canvas_width, y, fill="lightgray", width=1)
            if i != 0:
                self.canvas.create_text(self.origin_x + 15, y, text=str(i), font=("Arial", 8))

        # Draw axes
        self.canvas.create_line(0, self.origin_y, self.canvas_width, self.origin_y, width=2, arrow=tk.LAST)  # x-axis
        self.canvas.create_line(self.origin_x, self.canvas_height, self.origin_x, 0, width=2, arrow=tk.LAST)  # y-axis

        # Labels
        self.canvas.create_text(self.canvas_width - 10, self.origin_y - 10, text="x", font=("Arial", 12, "bold"))
        self.canvas.create_text(self.origin_x + 10, 10, text="y", font=("Arial", 12, "bold"))
        self.canvas.create_text(self.origin_x - 10, self.origin_y + 10, text="(0,0)", font=("Arial", 8))

    def on_canvas_click(self, event):
        # Check if clicking on existing points for dragging or selection
        for line_idx, line in enumerate(self.lines):
            for point_idx, point in enumerate(line['points']):
                canvas_x = self.origin_x + point[0] * 30
                canvas_y = self.origin_y - point[1] * 30
                if abs(event.x - canvas_x) < 10 and abs(event.y - canvas_y) < 10:
                    # Start dragging this point
                    self.dragging_point = (line_idx, point_idx)
                    self.drag_start = (event.x, event.y)
                    return

        # Check if clicking on lines for selection or parallel move
        for line_idx, line in enumerate(self.lines):
            if len(line['points']) == 2:
                x1, y1 = line['points'][0]
                x2, y2 = line['points'][1]
                canvas_x1 = self.origin_x + x1 * 30
                canvas_y1 = self.origin_y - y1 * 30
                canvas_x2 = self.origin_x + x2 * 30
                canvas_y2 = self.origin_y - y2 * 30

                # Distance from point to line formula
                numerator = abs((canvas_y2 - canvas_y1) * event.x - (canvas_x2 - canvas_x1) * event.y + canvas_x2 * canvas_y1 - canvas_y2 * canvas_x1)
                denominator = ((canvas_y2 - canvas_y1)**2 + (canvas_x2 - canvas_x1)**2)**0.5
                if denominator > 0 and numerator / denominator < 10:
                    # Select this line
                    self.select_line(line_idx)
                    self.dragging_line = line_idx
                    self.drag_start = (event.x, event.y)
                    return

        # If no existing elements clicked, start drawing a new line
        # Convert canvas coordinates to mathematical coordinates
        x = (event.x - self.origin_x) / 30
        y = (self.origin_y - event.y) / 30

        # Apply grid snapping if enabled
        if self.grid_snap_enabled:
            x = round(x * 2) / 2  # Snap to nearest 0.5
            y = round(y * 2) / 2  # Snap to nearest 0.5
        else:
            # Round to 1 decimal place
            x = round(x, 1)
            y = round(y, 1)

        # Create new line with first point
        new_line = {
            'points': [(x, y)],
            'point_ids': [],
            'line_id': None,
            'selected': False
        }

        # Draw point
        canvas_x = event.x
        canvas_y = event.y
        point_id = self.canvas.create_oval(canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3, fill="red")
        text_id = self.canvas.create_text(canvas_x, canvas_y-10, text=f"({x},{y})", font=("Arial", 8))
        new_line['point_ids'].append((point_id, text_id))

        self.lines.append(new_line)

    def draw_line(self):
        if len(self.points) == 2:
            x1, y1 = self.points[0]
            x2, y2 = self.points[1]

            # Convert to canvas coordinates
            canvas_x1 = self.origin_x + x1 * 30
            canvas_y1 = self.origin_y - y1 * 30
            canvas_x2 = self.origin_x + x2 * 30
            canvas_y2 = self.origin_y - y2 * 30

            # Draw line
            self.line_id = self.canvas.create_line(canvas_x1, canvas_y1, canvas_x2, canvas_y2, fill="blue", width=2)

            # Draw equation on canvas
            self.draw_equation_on_canvas()

    def draw_equation_on_canvas(self):
        if len(self.points) == 2:
            x1, y1 = self.points[0]
            x2, y2 = self.points[1]

            if x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                y_intercept = y1 - slope * x1
                equation = f"y = {slope:.2f}x + {y_intercept:.2f}"
            else:
                equation = f"x = {x1:.1f}"

            # Update the equation display label
            self.equation_display.config(text=equation)
        else:
            self.equation_display.config(text="N/A")

    def draw_line_from_input(self):
        try:
            # Parse input
            p1_str = self.point1_entry.get().strip()
            p2_str = self.point2_entry.get().strip()

            if not p1_str or not p2_str:
                messagebox.showerror("Error", "Please enter both points")
                return

            p1 = tuple(map(float, p1_str.split(',')))
            p2 = tuple(map(float, p2_str.split(',')))

            if len(p1) != 2 or len(p2) != 2:
                messagebox.showerror("Error", "Please enter points as x,y")
                return

            # Create new line object
            new_line = {
                'points': [p1, p2],
                'point_ids': [],
                'line_id': None,
                'selected': False
            }

            # Add point IDs
            for i, point in enumerate(new_line['points']):
                x, y = point
                canvas_x = self.origin_x + x * 30
                canvas_y = self.origin_y - y * 30
                point_id = self.canvas.create_oval(canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3, fill="red")
                text_id = self.canvas.create_text(canvas_x, canvas_y-10, text=f"({x},{y})", font=("Arial", 8))
                new_line['point_ids'].append((point_id, text_id))

            # Draw the line
            x1, y1 = p1
            x2, y2 = p2
            canvas_x1 = self.origin_x + x1 * 30
            canvas_y1 = self.origin_y - y1 * 30
            canvas_x2 = self.origin_x + x2 * 30
            canvas_y2 = self.origin_y - y2 * 30
            new_line['line_id'] = self.canvas.create_line(canvas_x1, canvas_y1, canvas_x2, canvas_y2, fill="blue", width=3)

            # Add to lines list
            self.lines.append(new_line)

            # Select the new line
            self.select_line(len(self.lines) - 1)

        except ValueError:
            messagebox.showerror("Error", "Invalid point format. Use x,y")

    def draw_line_from_equation(self):
        try:
            import math
            import re
            # Safe eval context
            safe_dict = {
                "__builtins__": {},
                "math": math,
                "sqrt": math.sqrt,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "pi": math.pi,
                "e": math.e,
                "abs": abs,
                "pow": pow,
                "round": round,
                "int": int,
                "float": float
            }

            equation = self.equation_entry.get().strip().lower()

            # Handle different equation formats
            if "=" not in equation:
                messagebox.showerror("Error", "Equation must contain '='")
                return

            # Check for slope-intercept form: y = mx + b
            if equation.startswith("y = "):
                eq_part = equation[4:].strip()

                # Check for vertical line (x = constant)
                if eq_part.startswith("x = "):
                    try:
                        x_expr = eq_part[4:].strip()
                        x_val = eval(x_expr, safe_dict)
                        # Create two points for vertical line
                        self.clear_canvas()
                        self.points = [(x_val, -5), (x_val, 5)]
                        self.draw_line()
                        self.calculate_properties()
                        return
                    except:
                        messagebox.showerror("Error", "Invalid x value for vertical line")
                        return

                # Parse y = mx + b format
                if "x" not in eq_part:
                    messagebox.showerror("Error", "Equation must contain 'x'")
                    return

                # Split by 'x'
                parts = eq_part.split('x')
                if len(parts) != 2:
                    messagebox.showerror("Error", "Invalid equation format. Use 'y = mx + b'")
                    return

                # Parse slope (coefficient of x)
                slope_part = parts[0].strip()
                if slope_part == "" or slope_part == "+":
                    slope = 1.0
                elif slope_part == "-":
                    slope = -1.0
                else:
                    try:
                        slope = eval(slope_part, safe_dict)
                    except:
                        messagebox.showerror("Error", "Invalid slope expression")
                        return

                # Parse intercept (constant term)
                intercept_part = parts[1].strip()
                if intercept_part.startswith('+'):
                    intercept_part = intercept_part[1:].strip()
                if intercept_part:
                    try:
                        intercept = eval(intercept_part, safe_dict)
                    except:
                        messagebox.showerror("Error", "Invalid intercept expression")
                        return
                else:
                    intercept = 0.0

            else:
                # Handle general linear equations like "2y = 2x + 1"
                # Split by '='
                left, right = equation.split('=', 1)
                left = left.strip()
                right = right.strip()

                # Parse left side (contains y and possibly x)
                # Parse right side (constant terms and possibly x)

                # Extract coefficients using regex
                # Pattern for terms like: coefficient * variable
                def parse_term(term):
                    term = term.strip()
                    if not term:
                        return 0

                    # Handle cases like "2y", "-y", "y", "3x", etc.
                    match = re.match(r'^([+-]?\s*\d*\.?\d*/?\d*\(?\d*\)?)\s*\*?\s*([xy])$', term.replace(' ', ''))
                    if match:
                        coeff_str, var = match.groups()
                        coeff_str = coeff_str.strip()
                        if coeff_str == '' or coeff_str == '+':
                            coeff = 1.0
                        elif coeff_str == '-':
                            coeff = -1.0
                        else:
                            try:
                                coeff = eval(coeff_str, safe_dict)
                            except:
                                coeff = 0
                        return (coeff, var)
                    else:
                        # Try to evaluate as constant
                        try:
                            return eval(term, safe_dict)
                        except:
                            return 0

                # Parse all terms
                left_terms = re.split(r'([+-])', left)
                right_terms = re.split(r'([+-])', right)

                # Combine signs with terms
                def combine_terms(terms):
                    combined = []
                    i = 0
                    while i < len(terms):
                        if terms[i] in ['+', '-']:
                            if i + 1 < len(terms):
                                term = terms[i] + terms[i + 1]
                                combined.append(term)
                                i += 2
                            else:
                                i += 1
                        else:
                            combined.append(terms[i])
                            i += 1
                    return combined

                left_combined = combine_terms(left_terms)
                right_combined = combine_terms(right_terms)

                # Initialize coefficients
                a = 0  # coefficient of y
                b = 0  # coefficient of x
                c = 0  # constant term

                # Parse left side
                for term in left_combined:
                    parsed = parse_term(term)
                    if isinstance(parsed, tuple):
                        coeff, var = parsed
                        if var == 'y':
                            a += coeff
                        elif var == 'x':
                            b += coeff
                    else:
                        c -= parsed  # Move to right side

                # Parse right side
                for term in right_combined:
                    parsed = parse_term(term)
                    if isinstance(parsed, tuple):
                        coeff, var = parsed
                        if var == 'y':
                            a -= coeff  # Move to left side
                        elif var == 'x':
                            b -= coeff  # Move to left side
                    else:
                        c += parsed

                # Now we have: a*y + b*x = c
                # Convert to slope-intercept form: y = (c - b*x)/a = (-b/a)*x + c/a

                if a == 0:
                    if b == 0:
                        messagebox.showerror("Error", "Invalid equation - no y variable")
                        return
                    else:
                        # Vertical line: b*x = c => x = c/b
                        x_val = c / b
                        self.clear_canvas()
                        self.points = [(x_val, -5), (x_val, 5)]
                        self.draw_line()
                        self.calculate_properties()
                        return

                slope = -b / a
                intercept = c / a

            # Create two points based on the equation
            # Use x = -5 and x = 5 to get good range
            x1, x2 = -5, 5
            y1 = slope * x1 + intercept
            y2 = slope * x2 + intercept

            # Create new line object
            new_line = {
                'points': [(x1, y1), (x2, y2)],
                'point_ids': [],
                'line_id': None,
                'selected': False
            }

            # Add point IDs
            for i, point in enumerate(new_line['points']):
                x, y = point
                canvas_x = self.origin_x + x * 30
                canvas_y = self.origin_y - y * 30
                point_id = self.canvas.create_oval(canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3, fill="red")
                text_id = self.canvas.create_text(canvas_x, canvas_y-10, text=f"({x},{y})", font=("Arial", 8))
                new_line['point_ids'].append((point_id, text_id))

            # Draw the line
            canvas_x1 = self.origin_x + x1 * 30
            canvas_y1 = self.origin_y - y1 * 30
            canvas_x2 = self.origin_x + x2 * 30
            canvas_y2 = self.origin_y - y2 * 30
            new_line['line_id'] = self.canvas.create_line(canvas_x1, canvas_y1, canvas_x2, canvas_y2, fill="blue", width=3)

            # Add to lines list
            self.lines.append(new_line)

            # Select the new line
            self.select_line(len(self.lines) - 1)

        except Exception as e:
            messagebox.showerror("Error", f"Invalid equation format.\nExamples:\ny = 2x + 1\n2y = 2x + 1\ny - x = 0.5\n3y + 2x = 6\nError: {str(e)}")

    def calculate_properties(self):
        if len(self.points) == 2:
            x1, y1 = self.points[0]
            x2, y2 = self.points[1]

            # Calculate distance between points
            distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            self.distance_label.config(text=f"{distance:.2f}")

            # Calculate slope
            if x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                self.slope_label.config(text=f"{slope:.2f}")
            else:
                self.slope_label.config(text="undefined (vertical line)")

            # Calculate y-intercept (b in y = mx + b)
            if x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                y_intercept = y1 - slope * x1
                self.y_intercept_label.config(text=f"{y_intercept:.2f}")
            else:
                self.y_intercept_label.config(text="N/A (vertical line)")

            # Calculate x-intercept
            if y2 - y1 != 0 and x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                if slope != 0:
                    x_intercept = -y1 / slope + x1
                    self.x_intercept_label.config(text=f"{x_intercept:.2f}")
                else:
                    self.x_intercept_label.config(text="N/A (horizontal line)")
            else:
                self.x_intercept_label.config(text="N/A")
        else:
            self.distance_label.config(text="N/A")

    def on_canvas_drag(self, event):
        if self.dragging_point is not None:
            line_idx, point_idx = self.dragging_point

            # Update point position
            x = (event.x - self.origin_x) / 30
            y = (self.origin_y - event.y) / 30

            # Apply grid snapping if enabled
            if self.grid_snap_enabled:
                x = round(x * 2) / 2  # Snap to nearest 0.5
                y = round(y * 2) / 2  # Snap to nearest 0.5
            else:
                x = round(x, 1)
                y = round(y, 1)

            # Update point in the line
            self.lines[line_idx]['points'][point_idx] = (x, y)

            # Update point display
            canvas_x = self.origin_x + x * 30
            canvas_y = self.origin_y - y * 30
            point_id, text_id = self.lines[line_idx]['point_ids'][point_idx]
            self.canvas.coords(point_id, canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3)
            self.canvas.coords(text_id, canvas_x, canvas_y-10)
            self.canvas.itemconfig(text_id, text=f"({x},{y})")

            # Update line and calculations
            self.redraw_all_lines()
            if self.selected_line_index == line_idx:
                self.calculate_properties_for_line(line_idx)

        elif self.dragging_line is not None:
            # Calculate translation
            dx = (event.x - self.drag_start[0]) / 30
            dy = (self.drag_start[1] - event.y) / 30

            # Move both points of the selected line
            line = self.lines[self.dragging_line]
            line['points'][0] = (line['points'][0][0] + dx, line['points'][0][1] + dy)
            line['points'][1] = (line['points'][1][0] + dx, line['points'][1][1] + dy)

            # Update drag start
            self.drag_start = (event.x, event.y)

            # Update display
            self.redraw_all_lines()
            self.calculate_properties_for_line(self.dragging_line)

    def on_canvas_release(self, event):
        self.dragging_point = None
        self.dragging_line = False
        self.drag_start = None

    def update_line_and_calculations(self):
        if self.line_id:
            self.canvas.delete(self.line_id)
        self.draw_line()
        self.calculate_properties()

    def update_display(self):
        # Update point positions
        for i, point in enumerate(self.points):
            x, y = point
            canvas_x = self.origin_x + x * 30
            canvas_y = self.origin_y - y * 30
            point_id, text_id = self.point_ids[i]
            self.canvas.coords(point_id, canvas_x-3, canvas_y-3, canvas_x+3, canvas_y+3)
            self.canvas.coords(text_id, canvas_x, canvas_y-10)
            self.canvas.itemconfig(text_id, text=f"({x:.1f},{y:.1f})")

        # Update line and equation
        self.update_line_and_calculations()

    def set_scale(self):
        try:
            new_scale = int(self.scale_entry.get().strip())
            if new_scale < 10 or new_scale > 50:
                messagebox.showerror("Error", "Scale must be between 10 and 50")
                return
            self.scale = new_scale
            # Redraw everything with new scale
            self.clear_canvas()
            messagebox.showinfo("Scale Updated", f"Scale set to {self.scale} pixels per unit")
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid integer for scale")

    def select_line(self, line_index):
        # Deselect all lines first
        for line in self.lines:
            line['selected'] = False

        # Select the specified line
        if line_index < len(self.lines):
            self.lines[line_index]['selected'] = True
            self.selected_line_index = line_index

            # Update display colors
            self.redraw_all_lines()

            # Update calculations for selected line
            if len(self.lines[line_index]['points']) == 2:
                self.calculate_properties_for_line(line_index)

    def erase_selected(self):
        if self.selected_line_index is not None and self.selected_line_index < len(self.lines):
            line = self.lines[self.selected_line_index]

            # Delete canvas elements
            for point_id, text_id in line['point_ids']:
                self.canvas.delete(point_id)
                self.canvas.delete(text_id)
            if line['line_id']:
                self.canvas.delete(line['line_id'])

            # Remove from lines list
            self.lines.pop(self.selected_line_index)

            # Reset selection
            self.selected_line_index = None

            # Update equation display
            self.equation_display.config(text="N/A")
            self.update_calculations_display()

    def redraw_all_lines(self):
        # Clear all lines and redraw them with correct colors
        for line in self.lines:
            if line['line_id']:
                self.canvas.delete(line['line_id'])

        for line in self.lines:
            if len(line['points']) == 2:
                x1, y1 = line['points'][0]
                x2, y2 = line['points'][1]

                canvas_x1 = self.origin_x + x1 * 30
                canvas_y1 = self.origin_y - y1 * 30
                canvas_x2 = self.origin_x + x2 * 30
                canvas_y2 = self.origin_y - y2 * 30

                # Use different color for selected line
                color = "red" if line['selected'] else "blue"
                line['line_id'] = self.canvas.create_line(canvas_x1, canvas_y1, canvas_x2, canvas_y2, fill=color, width=3)

    def calculate_properties_for_line(self, line_index):
        line = self.lines[line_index]
        if len(line['points']) == 2:
            x1, y1 = line['points'][0]
            x2, y2 = line['points'][1]

            # Calculate distance between points
            distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            self.distance_label.config(text=f"{distance:.2f}")

            # Calculate slope
            if x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                self.slope_label.config(text=f"{slope:.2f}")
            else:
                self.slope_label.config(text="undefined (vertical line)")

            # Calculate y-intercept (b in y = mx + b)
            if x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                y_intercept = y1 - slope * x1
                self.y_intercept_label.config(text=f"{y_intercept:.2f}")
            else:
                self.y_intercept_label.config(text="N/A (vertical line)")

            # Calculate x-intercept
            if y2 - y1 != 0 and x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                if slope != 0:
                    x_intercept = -y1 / slope + x1
                    self.x_intercept_label.config(text=f"{x_intercept:.2f}")
                else:
                    self.x_intercept_label.config(text="N/A (horizontal line)")
            else:
                self.x_intercept_label.config(text="N/A")

            # Update equation display
            if x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                y_intercept = y1 - slope * x1
                equation = f"y = {slope:.2f}x + {y_intercept:.2f}"
            else:
                equation = f"x = {x1:.1f}"
            self.equation_display.config(text=equation)

    def update_calculations_display(self):
        if self.selected_line_index is None:
            self.equation_display.config(text="N/A")
            self.slope_label.config(text="N/A")
            self.y_intercept_label.config(text="N/A")
            self.x_intercept_label.config(text="N/A")
            self.distance_label.config(text="N/A")

    def toggle_grid_snap(self):
        self.grid_snap_enabled = not self.grid_snap_enabled
        status = "ON" if self.grid_snap_enabled else "OFF"
        messagebox.showinfo("Grid Snap", f"Grid snap is now {status}.\nPoints will snap to nearest 0.5 units when enabled.")

    def erase_last_point(self):
        if self.points:
            # Remove last point
            self.points.pop()
            if self.point_ids:
                point_id, text_id = self.point_ids.pop()
                self.canvas.delete(point_id)
                self.canvas.delete(text_id)

            # Remove line if only one point left
            if len(self.points) < 2:
                if self.line_id:
                    self.canvas.delete(self.line_id)
                    self.line_id = None
                self.equation_display.config(text="N/A")
                self.slope_label.config(text="N/A")
                self.y_intercept_label.config(text="N/A")
                self.x_intercept_label.config(text="N/A")

    def show_equation(self):
        if len(self.points) == 2:
            x1, y1 = self.points[0]
            x2, y2 = self.points[1]

            # Calculate distance
            distance = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5

            if x2 - x1 != 0:
                slope = (y2 - y1) / (x2 - x1)
                y_intercept = y1 - slope * x1
                equation = f"y = {slope:.2f}x + {y_intercept:.2f}"
                explanation = f"""
Line Equation: {equation}

Distance between points: √[({x2:.1f} - {x1:.1f})² + ({y2:.1f} - {y1:.1f})²] = {distance:.2f}

This equation is in the form y = mx + b, where:
- m (slope) = {slope:.2f} = rise/run = ({y2:.1f} - {y1:.1f}) / ({x2:.1f} - {x1:.1f})
- b (y-intercept) = {y_intercept:.2f} = the y-value where the line crosses the y-axis (x=0)

The y-intercept (b) is highlighted because it's where the line crosses the y-axis.
                """
            else:
                equation = f"x = {x1:.1f}"
                explanation = f"""
Line Equation: {equation}

Distance between points: √[({x2:.1f} - {x1:.1f})² + ({y2:.1f} - {y1:.1f})²] = {distance:.2f}

This is a vertical line where x is always {x1:.1f}.
Vertical lines don't have a y-intercept in the traditional sense.
                """
        else:
            explanation = "Please draw a line first by placing two points."

        messagebox.showinfo("Line Equation & Distance", explanation)

    def clear_canvas(self):
        # Delete all canvas elements for lines
        for line in self.lines:
            for point_id, text_id in line['point_ids']:
                self.canvas.delete(point_id)
                self.canvas.delete(text_id)
            if line['line_id']:
                self.canvas.delete(line['line_id'])

        # Reset data structures
        self.lines = []
        self.selected_line_index = None
        self.dragging_point = None
        self.dragging_line = None
        self.drag_start = None

        # Reset displays
        self.equation_display.config(text="N/A")
        self.slope_label.config(text="N/A")
        self.y_intercept_label.config(text="N/A")
        self.x_intercept_label.config(text="N/A")
        self.distance_label.config(text="N/A")
        self.point1_entry.delete(0, tk.END)
        self.point2_entry.delete(0, tk.END)

        # Redraw coordinate plane
        self.draw_coordinate_plane()

    def show_help(self):
        help_text = """
Math Demo Studio Help:

1. Click on the canvas to place two points and draw a line.
2. Or enter coordinates manually and click "Draw Line".
3. Or enter an equation like "y = 2x + 1" and click "Draw from Equation".
4. The app will calculate and display:
   - Slope (m): Change in y over change in x
   - Y-Intercept (b): Where the line crosses the y-axis
   - X-Intercept: Where the line crosses the x-axis
   - Distance: Distance between the two points using distance formula

Interactive Features:
- Drag points: Click and drag red points to move them and adjust the line
- Parallel move: Click and drag the blue line to move it parallel to itself
- Erase Last Point: Remove the most recently placed point
- Toggle Grid Snap: Enable/disable snapping points to nearest 0.5 units for precision
- Show Equation: Display the line equation in y = mx + b form with explanations

Equation Input Examples:
- y = 2x + 1 (slope-intercept form)
- 2y = 2x + 1 (general linear equation)
- y - x = 0.5 (standard form)
- 3y + 2x = 6 (standard form with coefficients)
- y = 27x + 2.5 (integers and decimals)
- y = (4/5)x - (1/2) (fractions and parentheses)
- y = x = 3/2 (vertical line with fraction)

Coordinate System:
- Origin (0,0) is at the center
- Each grid square represents 1 unit
- X increases to the right, Y increases upward

Try drawing different lines and experimenting with the interactive features!
        """
        messagebox.showinfo("Help", help_text)

if __name__ == "__main__":
    root = tk.Tk()
    app = MathDemoStudio(root)
    root.mainloop()