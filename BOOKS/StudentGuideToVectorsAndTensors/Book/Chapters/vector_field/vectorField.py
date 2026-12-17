#!/usr/bin/env python3
"""
Vector Field Plotter - GUI Version (2D + 3D)
--------------------------------------------
- Sample fields and custom equations (2D or 3D)
- Density slider, arrow-length slider
- Normalize, snap-to-grid, start-at-point, 3D mode checkboxes
- Plots appear inside the window

Requirements:
    pip install numpy matplotlib
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401


class VectorFieldApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Vector Field Plotter")
        self.root.geometry("1200x800")

        self.samples_2d = {
            "Rotation (counter-clockwise)": ("-y", "x", None),
            "Source (radial outflow)": ("x", "y", None),
            "Sink (radial inflow)": ("-x", "-y", None),
            "Shear flow": ("y", "0", None),
            "Saddle": ("x", "-y", None),
            "Gentle wave": ("1", "0.3*np.sin(x)", None),
            "Spiral": ("-y + 0.1*x", "x + 0.1*y", None),
        }

        self.samples_3d = {
            "Uniform +z": ("0", "0", "1"),
            "Rotation in xy": ("-y", "x", "0"),
            "Radial source": ("x", "y", "z"),
            "Helix-like": ("-y", "x", "0.5"),
            "Sink": ("-x", "-y", "-z"),
        }

        self.create_widgets()
        self.plot_field("-y", "x", None, "Rotation (counter-clockwise)")

    def create_widgets(self):
        control_frame = ttk.Frame(self.root, padding=10)
        control_frame.pack(side=tk.LEFT, fill=tk.Y)

        # 3D toggle at top
        self.is_3d = tk.BooleanVar(value=False)
        ttk.Checkbutton(control_frame, text="3D Vector Field",
                        variable=self.is_3d,
                        command=self.on_3d_toggle).pack(anchor=tk.W, pady=(0, 2))

        self.single_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(control_frame, text="Single Vector (zoom)",
                        variable=self.single_var,
                        command=self.on_single_toggle).pack(anchor=tk.W, pady=(0, 5))

        point_frame = ttk.Frame(control_frame)
        point_frame.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(point_frame, text="x:").pack(side=tk.LEFT)
        self.px_entry = ttk.Entry(point_frame, width=6)
        self.px_entry.insert(0, "1")
        self.px_entry.pack(side=tk.LEFT, padx=(2, 6))
        ttk.Label(point_frame, text="y:").pack(side=tk.LEFT)
        self.py_entry = ttk.Entry(point_frame, width=6)
        self.py_entry.insert(0, "1")
        self.py_entry.pack(side=tk.LEFT, padx=(2, 6))
        ttk.Label(point_frame, text="z:").pack(side=tk.LEFT)
        self.pz_entry = ttk.Entry(point_frame, width=6)
        self.pz_entry.insert(0, "0")
        self.pz_entry.pack(side=tk.LEFT, padx=(2, 0))
        self.pz_entry.config(state="disabled")

        # Animation controls
        anim_frame = ttk.LabelFrame(control_frame, text="Animate sweep", padding=5)
        anim_frame.pack(fill=tk.X, pady=(5, 8))

        row1 = ttk.Frame(anim_frame)
        row1.pack(fill=tk.X)
        ttk.Label(row1, text="x min:").pack(side=tk.LEFT)
        self.xmin_entry = ttk.Entry(row1, width=6)
        self.xmin_entry.insert(0, "-5")
        self.xmin_entry.pack(side=tk.LEFT, padx=2)
        ttk.Label(row1, text="x max:").pack(side=tk.LEFT)
        self.xmax_entry = ttk.Entry(row1, width=6)
        self.xmax_entry.insert(0, "5")
        self.xmax_entry.pack(side=tk.LEFT, padx=2)

        row2 = ttk.Frame(anim_frame)
        row2.pack(fill=tk.X, pady=(3, 0))
        ttk.Label(row2, text="y min:").pack(side=tk.LEFT)
        self.ymin_entry = ttk.Entry(row2, width=6)
        self.ymin_entry.insert(0, "0")
        self.ymin_entry.pack(side=tk.LEFT, padx=2)
        ttk.Label(row2, text="y max:").pack(side=tk.LEFT)
        self.ymax_entry = ttk.Entry(row2, width=6)
        self.ymax_entry.insert(0, "0")
        self.ymax_entry.pack(side=tk.LEFT, padx=2)

        self.anim_btn = ttk.Button(anim_frame, text="Animate", command=self.start_animation)
        self.anim_btn.pack(fill=tk.X, pady=(5, 0))
        self.anim_running = False

        ttk.Label(control_frame, text="Sample Fields", font=("Arial", 12, "bold")).pack(anchor=tk.W, pady=(0, 5))

        self.sample_list = tk.Listbox(control_frame, height=8, width=34)
        self.update_sample_list()
        self.sample_list.pack(fill=tk.X, pady=(0, 10))
        self.sample_list.bind("<<ListboxSelect>>", self.on_sample_select)

        ttk.Separator(control_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=8)

        ttk.Label(control_frame, text="Custom Field", font=("Arial", 12, "bold")).pack(anchor=tk.W)

        ttk.Label(control_frame, text="U(x, y, z) =").pack(anchor=tk.W, pady=(5, 0))
        u_frame = ttk.Frame(control_frame)
        u_frame.pack(fill=tk.X, pady=(0, 5))
        self.u_entry = ttk.Entry(u_frame, width=28)
        self.u_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.u_entry.insert(0, "-y")
        self.plot_u_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(u_frame, text="Plot", variable=self.plot_u_var,
                        command=self.on_plot_component).pack(side=tk.LEFT, padx=(5, 0))

        ttk.Label(control_frame, text="V(x, y, z) =").pack(anchor=tk.W)
        v_frame = ttk.Frame(control_frame)
        v_frame.pack(fill=tk.X, pady=(0, 5))
        self.v_entry = ttk.Entry(v_frame, width=28)
        self.v_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.v_entry.insert(0, "x")
        self.plot_v_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(v_frame, text="Plot", variable=self.plot_v_var,
                        command=self.on_plot_component).pack(side=tk.LEFT, padx=(5, 0))

        ttk.Label(control_frame, text="W(x, y, z) =").pack(anchor=tk.W)
        self.w_entry = ttk.Entry(control_frame, width=34)
        self.w_entry.pack(fill=tk.X, pady=(0, 10))
        self.w_entry.insert(0, "0")
        self.w_entry.config(state="disabled")

        ttk.Button(control_frame, text="Plot Custom Field", command=self.plot_custom).pack(fill=tk.X, pady=(0, 10))

        # Density
        ttk.Label(control_frame, text="Density").pack(anchor=tk.W, pady=(5, 0))
        self.density_slider = ttk.Scale(control_frame, from_=4, to=20, orient=tk.HORIZONTAL,
                                        command=self.on_density_change)
        self.density_slider.set(8)
        self.density_slider.pack(fill=tk.X)
        self.density_label = ttk.Label(control_frame, text="8")
        self.density_label.pack(anchor=tk.W)

        # Arrow length
        ttk.Label(control_frame, text="Arrow Length").pack(anchor=tk.W, pady=(8, 0))
        self.length_slider = ttk.Scale(control_frame, from_=0.1, to=5.0, orient=tk.HORIZONTAL,
                                       command=self.on_length_change)
        self.length_slider.set(1.0)
        self.length_slider.pack(fill=tk.X)
        self.length_label = ttk.Label(control_frame, text="1.0")
        self.length_label.pack(anchor=tk.W)

        # Checkboxes
        self.normalize_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(control_frame, text="Normalize arrows",
                        variable=self.normalize_var,
                        command=self.on_normalize_toggle).pack(anchor=tk.W, pady=(8, 2))

        self.snap_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(control_frame, text="Snap to grid",
                        variable=self.snap_var,
                        command=self.on_snap_toggle).pack(anchor=tk.W, pady=(0, 2))

        self.tail_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(control_frame, text="Start arrows at grid point",
                        variable=self.tail_var,
                        command=self.on_tail_toggle).pack(anchor=tk.W, pady=(0, 5))

        ttk.Label(control_frame, text="Grid step:").pack(anchor=tk.W)
        self.step_entry = ttk.Entry(control_frame, width=10)
        self.step_entry.insert(0, "1")
        self.step_entry.pack(anchor=tk.W, pady=(0, 10))
        self.step_entry.bind("<Return>", lambda e: self._replot())

        ttk.Label(control_frame, text="Tips:", font=("Arial", 10, "bold")).pack(anchor=tk.W)
        tips = (
            "Use x, y, z, and np.\n"
            "2D examples:\n"
            "  -y , x , 0\n"
            "3D examples:\n"
            "  -y , x , 1\n"
            "  x , y , z"
        )
        ttk.Label(control_frame, text=tips, justify=tk.LEFT, wraplength=240).pack(anchor=tk.W)

        # Plot area
        self.plot_frame = ttk.Frame(self.root)
        self.plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.fig = Figure(figsize=(8, 7), dpi=100)
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame)
        self.toolbar.update()

    def update_sample_list(self):
        self.sample_list.delete(0, tk.END)
        samples = self.samples_3d if self.is_3d.get() else self.samples_2d
        for name in samples:
            self.sample_list.insert(tk.END, name)

    def start_animation(self):
        if not self.single_var.get():
            messagebox.showinfo("Animation", "Turn on 'Single Vector (zoom)' first.")
            return
        if self.anim_running:
            self.anim_running = False
            self.anim_btn.config(text="Animate")
            return

        try:
            xmin = float(self.xmin_entry.get())
            xmax = float(self.xmax_entry.get())
            ymin = float(self.ymin_entry.get())
            ymax = float(self.ymax_entry.get())
        except ValueError:
            messagebox.showerror("Input Error", "Min/max values must be numbers.")
            return

        self.anim_running = True
        self.anim_btn.config(text="Stop")
        self.anim_steps = 60
        self.anim_i = 0
        self.anim_xmin, self.anim_xmax = xmin, xmax
        self.anim_ymin, self.anim_ymax = ymin, ymax
        self._animate_step()

    def _animate_step(self):
        if not self.anim_running or self.anim_i >= self.anim_steps:
            self.anim_running = False
            self.anim_btn.config(text="Animate")
            return

        t = self.anim_i / (self.anim_steps - 1)
        px = self.anim_xmin + t * (self.anim_xmax - self.anim_xmin)
        py = self.anim_ymin + t * (self.anim_ymax - self.anim_ymin)

        # Update the point entries so the single-vector plot uses them
        self.px_entry.delete(0, tk.END)
        self.px_entry.insert(0, f"{px:.3f}")
        self.py_entry.delete(0, tk.END)
        self.py_entry.insert(0, f"{py:.3f}")

        self._replot()
        self.anim_i += 1
        self.root.after(50, self._animate_step)  # ~20 fps

    def on_single_toggle(self):
        self._replot()

    def on_3d_toggle(self):
        is3d = self.is_3d.get()
        self.w_entry.config(state="normal" if is3d else "disabled")
        self.pz_entry.config(state="normal" if is3d else "disabled")
        if not is3d:
            self.w_entry.delete(0, tk.END)
            self.w_entry.insert(0, "0")
            self.pz_entry.delete(0, tk.END)
            self.pz_entry.insert(0, "0")
        self.update_sample_list()
        # Recreate axes
        self.fig.clear()
        if is3d:
            self.ax = self.fig.add_subplot(111, projection='3d')
        else:
            self.ax = self.fig.add_subplot(111)
        self._replot()

    def on_plot_component(self):
        self._replot()

    def on_sample_select(self, event):
        selection = self.sample_list.curselection()
        if not selection:
            return
        name = self.sample_list.get(selection[0])
        samples = self.samples_3d if self.is_3d.get() else self.samples_2d
        u_str, v_str, w_str = samples[name]
        self.u_entry.delete(0, tk.END)
        self.u_entry.insert(0, u_str)
        self.v_entry.delete(0, tk.END)
        self.v_entry.insert(0, v_str)
        if w_str is not None:
            self.w_entry.delete(0, tk.END)
            self.w_entry.insert(0, w_str)
        self.plot_field(u_str, v_str, w_str, name)

    def plot_custom(self):
        u_str = self.u_entry.get().strip()
        v_str = self.v_entry.get().strip()
        w_str = self.w_entry.get().strip() if self.is_3d.get() else None
        if not u_str or not v_str or (self.is_3d.get() and not w_str):
            messagebox.showwarning("Input needed", "Please enter all components.")
            return
        title = f"v = ({u_str}, {v_str}" + (f", {w_str})" if w_str else ")")
        self.plot_field(u_str, v_str, w_str, title)

    def on_density_change(self, value):
        density = int(float(value))
        self.density_label.config(text=str(density))
        self._replot()

    def on_length_change(self, value):
        length = round(float(value), 2)
        self.length_label.config(text=str(length))
        self._replot()

    def on_normalize_toggle(self):
        self._replot()

    def on_snap_toggle(self):
        self._replot()

    def on_tail_toggle(self):
        self._replot()

    def _replot(self):
        u_str = self.u_entry.get().strip()
        v_str = self.v_entry.get().strip()
        w_str = self.w_entry.get().strip() if self.is_3d.get() else None
        if u_str and v_str and (not self.is_3d.get() or w_str):
            title = self.ax.get_title() or "Custom"
            self.plot_field(u_str, v_str, w_str, title)

    def plot_field(self, u_str, v_str, w_str, title):
        try:
            # If a "Plot" checkbox is checked, draw a normal 2D function plot instead
            if self.plot_u_var.get() or self.plot_v_var.get():
                self.ax.clear()
                x = np.linspace(-5, 5, 400)
                if self.plot_u_var.get():
                    def fu(xx):
                        return eval(u_str, {"__builtins__": {}, "np": np, "x": xx, "y": 0, "z": 0})
                    y_vals = fu(x)
                    self.ax.plot(x, y_vals, label=f"U = {u_str}")
                if self.plot_v_var.get():
                    def fv(xx):
                        return eval(v_str, {"__builtins__": {}, "np": np, "x": xx, "y": 0, "z": 0})
                    y_vals = fv(x)
                    self.ax.plot(x, y_vals, label=f"V = {v_str}")
                self.ax.set_title("Function plot")
                self.ax.set_xlabel("x")
                self.ax.set_ylabel("value")
                self.ax.grid(True, alpha=0.3)
                self.ax.axhline(0, color='black', linewidth=0.5)
                self.ax.legend()
                self.canvas.draw()
                return

            # Single-vector zoom mode
            if self.single_var.get():
                try:
                    px = float(self.px_entry.get())
                    py = float(self.py_entry.get())
                    pz = float(self.pz_entry.get()) if self.is_3d.get() else 0.0
                except ValueError:
                    messagebox.showerror("Input Error", "Point coordinates must be numbers.")
                    return

                def eval_at(expr, x, y, z):
                    return eval(expr, {"__builtins__": {}, "np": np, "x": x, "y": y, "z": z})

                U = eval_at(u_str, px, py, pz)
                V = eval_at(v_str, px, py, pz)
                W = eval_at(w_str, px, py, pz) if (w_str and self.is_3d.get()) else 0.0

                length_scale = float(self.length_slider.get())
                self.ax.clear()

                if self.is_3d.get():
                    self.ax.quiver(px, py, pz, U*length_scale, V*length_scale, W*length_scale,
                                   color='red', length=1, normalize=False)
                    self.ax.set_xlim(px-2, px+2)
                    self.ax.set_ylim(py-2, py+2)
                    self.ax.set_zlim(pz-2, pz+2)
                    self.ax.set_xlabel('x')
                    self.ax.set_ylabel('y')
                    self.ax.set_zlabel('z')
                else:
                    self.ax.quiver(px, py, U*length_scale, V*length_scale,
                                   color='red', scale=1, scale_units='xy', angles='xy', pivot='tail')
                    self.ax.set_xlim(px-3, px+3)
                    self.ax.set_ylim(py-3, py+3)
                    self.ax.set_aspect('equal', adjustable='box')
                    self.ax.grid(True, alpha=0.3)
                    self.ax.axhline(0, color='black', linewidth=0.5)
                    self.ax.axvline(0, color='black', linewidth=0.5)
                    self.ax.plot(px, py, 'ko')  # mark the point

                self.ax.set_title(f"Vector at ({px}, {py}" + (f", {pz})" if self.is_3d.get() else ")"))
                self.canvas.draw()
                return

            def make_func(expr):
                def f(X, Y, Z=None):
                    ns = {"__builtins__": {}, "np": np, "x": X, "y": Y}
                    if Z is not None:
                        ns["z"] = Z
                    result = eval(expr, ns)
                    if np.isscalar(result):
                        result = np.full_like(X, float(result), dtype=float)
                    return result
                return f

            fx = make_func(u_str)
            fy = make_func(v_str)
            fz = make_func(w_str) if w_str else None

            # Grid
            density = int(self.density_slider.get())
            if self.snap_var.get():
                try:
                    step = float(self.step_entry.get())
                    if step <= 0:
                        step = 1.0
                except ValueError:
                    step = 1.0
                coords = np.arange(-2, 2 + step/2, step) if self.is_3d.get() else np.arange(-5, 5 + step/2, step)
            else:
                lim = 2 if self.is_3d.get() else 5
                coords = np.linspace(-lim, lim, density)

            if self.is_3d.get():
                X, Y, Z = np.meshgrid(coords, coords, coords)
                U = fx(X, Y, Z)
                V = fy(X, Y, Z)
                W = fz(X, Y, Z)
                mag = np.sqrt(U**2 + V**2 + W**2)
            else:
                X, Y = np.meshgrid(coords, coords)
                U = fx(X, Y)
                V = fy(X, Y)
                W = None
                mag = np.sqrt(U**2 + V**2)

            length_scale = float(self.length_slider.get())
            pivot = 'tail' if self.tail_var.get() else 'mid'

            self.ax.clear()

            if self.normalize_var.get():
                mag_safe = np.where(mag == 0, 1, mag)
                if self.is_3d.get():
                    U_plot = (U / mag_safe) * length_scale
                    V_plot = (V / mag_safe) * length_scale
                    W_plot = (W / mag_safe) * length_scale
                    self.ax.quiver(X, Y, Z, U_plot, V_plot, W_plot, length=0.3, normalize=False, color='teal')
                else:
                    U_plot = (U / mag_safe) * length_scale
                    V_plot = (V / mag_safe) * length_scale
                    self.ax.quiver(X, Y, U_plot, V_plot, mag, cmap='viridis', pivot=pivot, scale=25)
            else:
                if self.is_3d.get():
                    U_plot = U * length_scale
                    V_plot = V * length_scale
                    W_plot = W * length_scale
                    self.ax.quiver(X, Y, Z, U_plot, V_plot, W_plot, length=0.15*length_scale, normalize=False, color='teal')
                else:
                    U_plot = U * length_scale
                    V_plot = V * length_scale
                    self.ax.quiver(X, Y, U_plot, V_plot, mag, cmap='viridis',
                                   pivot=pivot, scale=1, scale_units='xy', angles='xy')

            self.ax.set_title(title)
            if self.is_3d.get():
                self.ax.set_xlabel('x')
                self.ax.set_ylabel('y')
                self.ax.set_zlabel('z')
                lim = 2.5
                self.ax.set_xlim(-lim, lim)
                self.ax.set_ylim(-lim, lim)
                self.ax.set_zlim(-lim, lim)
            else:
                self.ax.set_xlabel('x')
                self.ax.set_ylabel('y')
                self.ax.set_xlim(-5.5, 5.5)
                self.ax.set_ylim(-5.5, 5.5)
                if self.snap_var.get():
                    try:
                        step = float(self.step_entry.get())
                        if step <= 0:
                            step = 1.0
                    except ValueError:
                        step = 1.0
                    ticks = np.arange(-5, 5 + step/2, step)
                    self.ax.set_xticks(ticks)
                    self.ax.set_yticks(ticks)
                else:
                    self.ax.set_xticks(np.arange(-5, 6, 1))
                    self.ax.set_yticks(np.arange(-5, 6, 1))
                self.ax.set_aspect('equal', adjustable='box')
                self.ax.grid(True, alpha=0.3)
                self.ax.axhline(0, color='black', linewidth=0.5)
                self.ax.axvline(0, color='black', linewidth=0.5)

            self.canvas.draw()

        except Exception as e:
            messagebox.showerror("Plot Error", f"Could not plot the field:\n{e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = VectorFieldApp(root)
    root.mainloop()