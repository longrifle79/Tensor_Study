import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class BasisVectorPlotter:
    def __init__(self, root):
        self.root = root
        self.root.title("Basis, Dual Basis, Vector & Covector Plotter")
        self.root.geometry("1320x900")

        # Current basis components
        self.e1x = tk.DoubleVar(value=1.0)
        self.e1y = tk.DoubleVar(value=0.0)
        self.e2x = tk.DoubleVar(value=0.0)
        self.e2y = tk.DoubleVar(value=1.0)
        self.Ax  = tk.DoubleVar(value=1.0)
        self.Ay  = tk.DoubleVar(value=1.0)

        # Rotation angles (degrees)
        self.rot1 = tk.DoubleVar(value=0.0)
        self.rot2 = tk.DoubleVar(value=0.0)

        # Magnitude scales
        self.mag1 = tk.DoubleVar(value=1.0)
        self.mag2 = tk.DoubleVar(value=1.0)

        # Visibility checkboxes – vectors
        self.show_e1   = tk.BooleanVar(value=True)
        self.show_e2   = tk.BooleanVar(value=True)
        self.show_eps1 = tk.BooleanVar(value=False)
        self.show_eps2 = tk.BooleanVar(value=False)
        self.show_A    = tk.BooleanVar(value=True)
        self.show_Ap   = tk.BooleanVar(value=False)
        self.show_Aflat= tk.BooleanVar(value=False)

        # Visibility checkboxes – grids
        self.show_ortho_grid = tk.BooleanVar(value=False)
        self.show_basis_grid = tk.BooleanVar(value=True)

        # Base vectors
        self.e1_base = np.array([self.e1x.get(), self.e1y.get()])
        self.e2_base = np.array([self.e2x.get(), self.e2y.get()])

        self.setup_ui()
        self.plot()

    def setup_ui(self):
        control = ttk.Frame(self.root, padding=10)
        control.pack(side=tk.LEFT, fill=tk.Y)

        # Basis vector 1
        ttk.Label(control, text="Basis vector e₁", font=("Arial", 11, "bold")).pack(pady=(5,2))
        ttk.Label(control, text="e₁_x").pack()
        ttk.Entry(control, textvariable=self.e1x, width=10).pack()
        ttk.Label(control, text="e₁_y").pack()
        ttk.Entry(control, textvariable=self.e1y, width=10).pack()

        ttk.Label(control, text="Rotate e₁ (degrees)").pack(pady=(8,0))
        ttk.Scale(control, from_=-180, to=180, orient=tk.HORIZONTAL,
                  variable=self.rot1, command=self.on_change, length=180).pack()

        ttk.Label(control, text="Magnitude e₁").pack(pady=(6,0))
        ttk.Scale(control, from_=0.1, to=3.0, orient=tk.HORIZONTAL,
                  variable=self.mag1, command=self.on_change, length=180).pack()

        # Basis vector 2
        ttk.Label(control, text="\nBasis vector e₂", font=("Arial", 11, "bold")).pack(pady=(12,2))
        ttk.Label(control, text="e₂_x").pack()
        ttk.Entry(control, textvariable=self.e2x, width=10).pack()
        ttk.Label(control, text="e₂_y").pack()
        ttk.Entry(control, textvariable=self.e2y, width=10).pack()

        ttk.Label(control, text="Rotate e₂ (degrees)").pack(pady=(8,0))
        ttk.Scale(control, from_=-180, to=180, orient=tk.HORIZONTAL,
                  variable=self.rot2, command=self.on_change, length=180).pack()

        ttk.Label(control, text="Magnitude e₂").pack(pady=(6,0))
        ttk.Scale(control, from_=0.1, to=3.0, orient=tk.HORIZONTAL,
                  variable=self.mag2, command=self.on_change, length=180).pack()

        # Vector A
        ttk.Label(control, text="\nVector A components\n(in orthonormal basis)", font=("Arial", 11, "bold")).pack(pady=(12,2))
        ttk.Label(control, text="A_x").pack()
        ttk.Entry(control, textvariable=self.Ax, width=10).pack()
        ttk.Label(control, text="A_y").pack()
        ttk.Entry(control, textvariable=self.Ay, width=10).pack()

        ttk.Button(control, text="Plot / Update Base", command=self.update_base_and_plot).pack(pady=12)
        ttk.Button(control, text="Reset Rotations & Magnitudes", command=self.reset_all).pack()

        # Visibility – vectors
        ttk.Label(control, text="\nShow / Hide Vectors", font=("Arial", 11, "bold")).pack(pady=(12,5))
        ttk.Checkbutton(control, text="e₁",     variable=self.show_e1,   command=self.plot).pack(anchor="w")
        ttk.Checkbutton(control, text="e₂",     variable=self.show_e2,   command=self.plot).pack(anchor="w")
        ttk.Checkbutton(control, text="ε¹",     variable=self.show_eps1, command=self.plot).pack(anchor="w")
        ttk.Checkbutton(control, text="ε²",     variable=self.show_eps2, command=self.plot).pack(anchor="w")
        ttk.Checkbutton(control, text="A",      variable=self.show_A,    command=self.plot).pack(anchor="w")
        ttk.Checkbutton(control, text="A'",     variable=self.show_Ap,   command=self.plot).pack(anchor="w")
        ttk.Checkbutton(control, text="A♭",     variable=self.show_Aflat,command=self.plot).pack(anchor="w")

        # Visibility – grids
        ttk.Label(control, text="\nShow / Hide Grids", font=("Arial", 11, "bold")).pack(pady=(12,5))
        ttk.Checkbutton(control, text="Orthonormal grid", variable=self.show_ortho_grid, command=self.plot).pack(anchor="w")
        ttk.Checkbutton(control, text="Basis-aligned grid", variable=self.show_basis_grid, command=self.plot).pack(anchor="w")

        # Live component legend
        ttk.Label(control, text="\nCurrent Components", font=("Arial", 11, "bold")).pack(pady=(12,5))
        self.legend_text = tk.Text(control, height=14, width=28, font=("Courier", 9), state="disabled")
        self.legend_text.pack(pady=5)

        self.fig, self.ax = plt.subplots(figsize=(7.6, 7.6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def rotate_vector(self, vec, angle_deg):
        theta = np.radians(angle_deg)
        c, s = np.cos(theta), np.sin(theta)
        R = np.array([[c, -s], [s, c]])
        return R @ vec

    def on_change(self, _=None):
        e1 = self.rotate_vector(self.e1_base, self.rot1.get()) * self.mag1.get()
        e2 = self.rotate_vector(self.e2_base, self.rot2.get()) * self.mag2.get()
        self.e1x.set(round(e1[0], 6))
        self.e1y.set(round(e1[1], 6))
        self.e2x.set(round(e2[0], 6))
        self.e2y.set(round(e2[1], 6))
        self.plot()

    def update_base_and_plot(self):
        self.e1_base = np.array([self.e1x.get(), self.e1y.get()])
        self.e2_base = np.array([self.e2x.get(), self.e2y.get()])
        self.rot1.set(0.0)
        self.rot2.set(0.0)
        self.mag1.set(1.0)
        self.mag2.set(1.0)
        self.plot()

    def reset_all(self):
        self.rot1.set(0.0)
        self.rot2.set(0.0)
        self.mag1.set(1.0)
        self.mag2.set(1.0)
        self.on_change()

    def compute_dual_basis(self, e1, e2):
        B = np.column_stack([e1, e2])
        try:
            B_inv = np.linalg.inv(B)
            return B_inv[0, :], B_inv[1, :]
        except np.linalg.LinAlgError:
            return np.zeros(2), np.zeros(2)

    def update_legend(self, e1, e2, eps1, eps2, A_ortho, A_new, A_flat):
        text = (
            f"e₁   : ({e1[0]:7.3f}, {e1[1]:7.3f})\n"
            f"e₂   : ({e2[0]:7.3f}, {e2[1]:7.3f})\n"
            f"ε¹   : ({eps1[0]:7.3f}, {eps1[1]:7.3f})\n"
            f"ε²   : ({eps2[0]:7.3f}, {eps2[1]:7.3f})\n"
            f"A    : ({A_ortho[0]:7.3f}, {A_ortho[1]:7.3f})\n"
            f"A'   : ({A_new[0]:7.3f}, {A_new[1]:7.3f})\n"
            f"A♭   : ({A_flat[0]:7.3f}, {A_flat[1]:7.3f})"
        )
        self.legend_text.config(state="normal")
        self.legend_text.delete("1.0", tk.END)
        self.legend_text.insert("1.0", text)
        self.legend_text.config(state="disabled")

    def draw_orthonormal_grid(self, max_range):
        for x in np.arange(-max_range, max_range + 0.5, 1):
            self.ax.axvline(x, color="gray", linewidth=0.4, alpha=0.25, zorder=0)
        for y in np.arange(-max_range, max_range + 0.5, 1):
            self.ax.axhline(y, color="gray", linewidth=0.4, alpha=0.25, zorder=0)

    def draw_basis_aligned_grid(self, e1, e2, max_range=6):
        n = int(max_range) + 1
        for i in range(-n, n + 1):
            p1 = -n * e1 + i * e2
            p2 =  n * e1 + i * e2
            self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                         color="gray", linewidth=0.7, alpha=0.45, zorder=1)
        for i in range(-n, n + 1):
            p1 = i * e1 - n * e2
            p2 = i * e1 + n * e2
            self.ax.plot([p1[0], p2[0]], [p1[1], p2[1]],
                         color="gray", linewidth=0.7, alpha=0.45, zorder=1)

    def plot(self):
        self.ax.clear()

        e1 = np.array([self.e1x.get(), self.e1y.get()])
        e2 = np.array([self.e2x.get(), self.e2y.get()])
        Ax = self.Ax.get()
        Ay = self.Ay.get()

        A_ortho = np.array([Ax, Ay])
        A_new_basis = Ax * e1 + Ay * e2

        eps1, eps2 = self.compute_dual_basis(e1, e2)
        A_flat = Ax * eps1 + Ay * eps2

        self.update_legend(e1, e2, eps1, eps2, A_ortho, A_new_basis, A_flat)

        all_vecs = np.vstack([e1, e2, eps1, eps2, A_ortho, A_new_basis, A_flat, [0, 0]])
        max_val = np.max(np.abs(all_vecs)) * 1.55 + 1.5
        self.ax.set_xlim(-max_val, max_val)
        self.ax.set_ylim(-max_val, max_val)
        self.ax.set_aspect("equal")

        # Grids (independent)
        if self.show_ortho_grid.get():
            self.draw_orthonormal_grid(max_val)
        if self.show_basis_grid.get():
            self.draw_basis_aligned_grid(e1, e2, max_range=max_val)

        self.ax.axhline(0, color="k", linewidth=0.6, zorder=2)
        self.ax.axvline(0, color="k", linewidth=0.6, zorder=2)

        # Basis vectors
        if self.show_e1.get():
            self.ax.arrow(0, 0, e1[0], e1[1], head_width=0.13, head_length=0.17,
                          fc="red", ec="red", linewidth=2.4, length_includes_head=True, zorder=3)
            self.ax.text(e1[0]*1.12, e1[1]*1.12, r"$\mathbf{e}_1$", color="red", fontsize=12, fontweight="bold")

        if self.show_e2.get():
            self.ax.arrow(0, 0, e2[0], e2[1], head_width=0.13, head_length=0.17,
                          fc="blue", ec="blue", linewidth=2.4, length_includes_head=True, zorder=3)
            self.ax.text(e2[0]*1.12, e2[1]*1.12, r"$\mathbf{e}_2$", color="blue", fontsize=12, fontweight="bold")

        # Dual basis
        if self.show_eps1.get():
            self.ax.arrow(0, 0, eps1[0], eps1[1], head_width=0.11, head_length=0.15,
                          fc="purple", ec="purple", linestyle="--", linewidth=1.9,
                          length_includes_head=True, zorder=3, alpha=0.9)
            self.ax.text(eps1[0]*1.15, eps1[1]*1.15, r"$\varepsilon^1$", color="purple", fontsize=12, fontweight="bold")

        if self.show_eps2.get():
            self.ax.arrow(0, 0, eps2[0], eps2[1], head_width=0.11, head_length=0.15,
                          fc="purple", ec="purple", linestyle="--", linewidth=1.9,
                          length_includes_head=True, zorder=3, alpha=0.9)
            self.ax.text(eps2[0]*1.15, eps2[1]*1.15, r"$\varepsilon^2$", color="purple", fontsize=12, fontweight="bold")

        # Vector A
        if self.show_A.get():
            self.ax.arrow(0, 0, A_ortho[0], A_ortho[1],
                          head_width=0.15, head_length=0.20,
                          fc="black", ec="black", linewidth=2.7,
                          length_includes_head=True, zorder=4)
            self.ax.text(A_ortho[0]*1.08, A_ortho[1]*1.08, r"$\mathbf{A}$",
                         color="black", fontsize=12, fontweight="bold")

        # A'
        if self.show_Ap.get():
            self.ax.arrow(0, 0, A_new_basis[0], A_new_basis[1],
                          head_width=0.15, head_length=0.20,
                          fc="orange", ec="orange", linewidth=2.9,
                          alpha=0.5, length_includes_head=True, zorder=5)
            self.ax.text(A_new_basis[0]*1.08, A_new_basis[1]*1.08,
                         r"$\mathbf{A}'$", color="darkorange", fontsize=12, fontweight="bold")

        # Covector A♭
        if self.show_Aflat.get():
            self.ax.arrow(0, 0, A_flat[0], A_flat[1],
                          head_width=0.14, head_length=0.18,
                          fc="teal", ec="teal", linestyle=":", linewidth=2.6,
                          length_includes_head=True, zorder=6, alpha=0.95)
            self.ax.text(A_flat[0]*1.10, A_flat[1]*1.10,
                         r"$\mathbf{A}^\flat$", color="teal", fontsize=13, fontweight="bold")

        self.ax.set_title("Rotate and scale the basis vectors with the sliders")
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = BasisVectorPlotter(root)
    root.mainloop()