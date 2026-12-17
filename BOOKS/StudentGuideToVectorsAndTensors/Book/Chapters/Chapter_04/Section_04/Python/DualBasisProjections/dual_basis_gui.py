#!/usr/bin/env python3
"""
GUI for Fleisch Section 4.5: Parallel and Perpendicular Projections
Shows original basis, dual basis, vector, and both types of components.
"""

import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class DualBasisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Fleisch §4.5 – Dual Basis & Projections")
        self.root.geometry("1100x750")
        self.root.minsize(800, 600)

        self.setup_ui()
        self.update_plot()

    def setup_ui(self):
        main = ttk.Frame(self.root)
        main.pack(fill=tk.BOTH, expand=True)

        # Control panel
        control = ttk.Frame(main)
        control.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(control, text="Basis Vectors", font=("Arial", 12, "bold")).pack(pady=5)

        ttk.Label(control, text="b1 = [x, y]").pack()
        self.b1x = tk.DoubleVar(value=1.0)
        self.b1y = tk.DoubleVar(value=1.0)
        ttk.Entry(control, textvariable=self.b1x, width=8).pack()
        ttk.Entry(control, textvariable=self.b1y, width=8).pack()

        ttk.Label(control, text="b2 = [x, y]").pack(pady=(10,0))
        self.b2x = tk.DoubleVar(value=0.0)
        self.b2y = tk.DoubleVar(value=1.0)
        ttk.Entry(control, textvariable=self.b2x, width=8).pack()
        ttk.Entry(control, textvariable=self.b2y, width=8).pack()

        ttk.Label(control, text="Vector components (contravariant)", font=("Arial", 10, "bold")).pack(pady=(20,5))
        ttk.Label(control, text="v¹ (along b1)").pack()
        self.v1 = tk.DoubleVar(value=3.0)
        ttk.Entry(control, textvariable=self.v1, width=8).pack()
        ttk.Label(control, text="v² (along b2)").pack()
        self.v2 = tk.DoubleVar(value=4.0)
        ttk.Entry(control, textvariable=self.v2, width=8).pack()

        ttk.Button(control, text="Update Plot", command=self.update_plot).pack(pady=20)

        # Projection type selector
        ttk.Label(control, text="Show projections:", font=("Arial", 10, "bold")).pack(pady=(10,5))
        self.proj_type = tk.StringVar(value="parallel")
        ttk.Radiobutton(control, text="Parallel (contravariant)", variable=self.proj_type,
                        value="parallel", command=self.update_plot).pack(anchor=tk.W)
        ttk.Radiobutton(control, text="Perpendicular (covariant)", variable=self.proj_type,
                        value="perpendicular", command=self.update_plot).pack(anchor=tk.W)
        ttk.Radiobutton(control, text="Both", variable=self.proj_type,
                        value="both", command=self.update_plot).pack(anchor=tk.W)

        self.show_components = tk.BooleanVar(value=False)
        ttk.Checkbutton(control, text="Show component vectors", variable=self.show_components,
                        command=self.update_plot).pack(anchor=tk.W, pady=(5,0))

        self.show_perp_components = tk.BooleanVar(value=False)
        ttk.Checkbutton(control, text="Show perpendicular component vectors",
                        variable=self.show_perp_components,
                        command=self.update_plot).pack(anchor=tk.W)

        # Manual axis limits
        ttk.Label(control, text="Axis limits (optional)", font=("Arial", 10, "bold")).pack(pady=(15,5))
        lim_frame = ttk.Frame(control)
        lim_frame.pack()
        ttk.Label(lim_frame, text="xmin").grid(row=0, column=0)
        ttk.Label(lim_frame, text="xmax").grid(row=0, column=1)
        ttk.Label(lim_frame, text="ymin").grid(row=2, column=0)
        ttk.Label(lim_frame, text="ymax").grid(row=2, column=1)
        self.xmin = tk.StringVar(value="")
        self.xmax = tk.StringVar(value="")
        self.ymin = tk.StringVar(value="")
        self.ymax = tk.StringVar(value="")
        ttk.Entry(lim_frame, textvariable=self.xmin, width=6).grid(row=1, column=0, padx=2)
        ttk.Entry(lim_frame, textvariable=self.xmax, width=6).grid(row=1, column=1, padx=2)
        ttk.Entry(lim_frame, textvariable=self.ymin, width=6).grid(row=3, column=0, padx=2)
        ttk.Entry(lim_frame, textvariable=self.ymax, width=6).grid(row=3, column=1, padx=2)

        self.info = tk.Text(control, height=14, width=32, font=("Courier", 9))
        self.info.pack(pady=10, fill=tk.Y, expand=True)

        # Plot frame that expands
        plot_frame = ttk.Frame(main)
        plot_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.fig, self.ax = plt.subplots()
        self.fig.subplots_adjust(left=0.1, right=0.95, top=0.9, bottom=0.1)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def compute_dual(self, b1, b2):
        B = np.column_stack((b1, b2))
        try:
            Q = np.linalg.inv(B)
            return Q[0], Q[1]
        except np.linalg.LinAlgError:
            return None, None

    def update_plot(self):
        try:
            b1 = np.array([self.b1x.get(), self.b1y.get()])
            b2 = np.array([self.b2x.get(), self.b2y.get()])
            v1 = self.v1.get()
            v2 = self.v2.get()
            v = v1 * b1 + v2 * b2
        except tk.TclError:
            return

        q1, q2 = self.compute_dual(b1, b2)
        if q1 is None:
            self.info.delete(1.0, tk.END)
            self.info.insert(tk.END, "Basis vectors are linearly dependent.")
            return

        A1 = np.dot(q1, v)
        A2 = np.dot(q2, v)

        self.ax.clear()

        # Plot
        self.ax.arrow(0, 0, b1[0], b1[1], head_width=0.08, head_length=0.12,
                      fc='blue', ec='blue', length_includes_head=True, label=r'$\hat{b}_1$')
        self.ax.arrow(0, 0, b2[0], b2[1], head_width=0.08, head_length=0.12,
                      fc='green', ec='green', length_includes_head=True, label=r'$\hat{b}_2$')

        # Plot dual basis at true scale
        self.ax.arrow(0, 0, q1[0], q1[1], head_width=0.06, head_length=0.1,
                      fc='red', ec='red', linestyle='--', length_includes_head=True, label=r'$\hat{q}_1$')
        self.ax.arrow(0, 0, q2[0], q2[1], head_width=0.06, head_length=0.1,
                      fc='orange', ec='orange', linestyle='--', length_includes_head=True, label=r'$\hat{q}_2$')

        self.ax.arrow(0, 0, v[0], v[1], head_width=0.1, head_length=0.15,
                      fc='purple', ec='purple', linewidth=2, length_includes_head=True, label=r'$\vec{v}$')

        # Parallel projection parallelogram (contravariant)
        p1 = v1 * b1
        p2 = v2 * b2
        show_parallel = self.proj_type.get() in ("parallel", "both")
        show_perp = self.proj_type.get() in ("perpendicular", "both")

        if show_parallel:
            self.ax.plot([p1[0], v[0]], [p1[1], v[1]], 'b:', alpha=0.6, linewidth=1.2)
            self.ax.plot([p2[0], v[0]], [p2[1], v[1]], 'g:', alpha=0.6, linewidth=1.2)
            if self.show_components.get():
                # Draw the actual component vectors
                self.ax.arrow(0, 0, p1[0], p1[1], head_width=0.06, head_length=0.1,
                              fc='blue', ec='blue', alpha=0.4, length_includes_head=True)
                self.ax.arrow(0, 0, p2[0], p2[1], head_width=0.06, head_length=0.1,
                              fc='green', ec='green', alpha=0.4, length_includes_head=True)

        # Perpendicular projections onto the original axes (Fleisch Fig. 4.12b style)
        # Drop perpendiculars from tip of v onto the lines of b1 and b2
        def foot_of_perpendicular(point, direction):
            d = direction / np.linalg.norm(direction)
            return np.dot(point, d) * d

        # Feet on the original basis directions
        foot_b1 = foot_of_perpendicular(v, b1)
        foot_b2 = foot_of_perpendicular(v, b2)

        if show_perp:
            # Perpendicular drop lines
            self.ax.plot([v[0], foot_b1[0]], [v[1], foot_b1[1]], 'r--', alpha=0.7, linewidth=1.2)
            self.ax.plot([v[0], foot_b2[0]], [v[1], foot_b2[1]], color='orange', linestyle='--', alpha=0.7, linewidth=1.2)
            self.ax.plot(foot_b1[0], foot_b1[1], 'ro', markersize=5)
            self.ax.plot(foot_b2[0], foot_b2[1], 'o', color='orange', markersize=5)

        if self.show_perp_components.get():
            # Component vectors along original basis using perpendicular lengths
            # These are longer and do not add back to v
            self.ax.arrow(0, 0, foot_b1[0], foot_b1[1], head_width=0.07, head_length=0.1,
                          fc='red', ec='red', alpha=0.5, length_includes_head=True)
            self.ax.arrow(0, 0, foot_b2[0], foot_b2[1], head_width=0.07, head_length=0.1,
                          fc='orange', ec='orange', alpha=0.5, length_includes_head=True)
            # Show the overshoot parallelogram
            overshoot = foot_b1 + foot_b2
            self.ax.plot([foot_b1[0], overshoot[0]], [foot_b1[1], overshoot[1]], 'r:', alpha=0.4)
            self.ax.plot([foot_b2[0], overshoot[0]], [foot_b2[1], overshoot[1]], color='orange', linestyle=':', alpha=0.4)
            self.ax.plot(overshoot[0], overshoot[1], 'kx', markersize=8, label='overshoot')

        self.ax.set_aspect('equal', adjustable='datalim')
        self.ax.grid(True, alpha=0.3)
        self.ax.legend(loc='best', fontsize=9)
        self.ax.set_title("Original Basis (solid) • Dual Basis (dashed)")
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("y")

        # Include all relevant points in the view limits
        all_pts = np.vstack([b1, b2, v, q1, q2, p1, p2, foot_b1, foot_b2, [0,0]])
        if self.show_perp_components.get():
            overshoot = foot_b1 + foot_b2
            all_pts = np.vstack([all_pts, overshoot])

        margin = 0.8
        auto_xmin = all_pts[:,0].min() - margin
        auto_xmax = all_pts[:,0].max() + margin
        auto_ymin = all_pts[:,1].min() - margin
        auto_ymax = all_pts[:,1].max() + margin

        # Use manual limits if provided
        try:
            xmin = float(self.xmin.get()) if self.xmin.get().strip() else auto_xmin
            xmax = float(self.xmax.get()) if self.xmax.get().strip() else auto_xmax
            ymin = float(self.ymin.get()) if self.ymin.get().strip() else auto_ymin
            ymax = float(self.ymax.get()) if self.ymax.get().strip() else auto_ymax
            self.ax.set_xlim(xmin, xmax)
            self.ax.set_ylim(ymin, ymax)
        except ValueError:
            self.ax.set_xlim(auto_xmin, auto_xmax)
            self.ax.set_ylim(auto_ymin, auto_ymax)

        self.canvas.draw()

        self.info.delete(1.0, tk.END)
        info = (
            f"Basis:\n"
            f"  b1 = [{b1[0]:.2f}, {b1[1]:.2f}]\n"
            f"  b2 = [{b2[0]:.2f}, {b2[1]:.2f}]\n\n"
            f"Vector (contravariant):\n"
            f"  v = {v1:.2f} b1 + {v2:.2f} b2\n"
            f"  = [{v[0]:.2f}, {v[1]:.2f}]\n\n"
            f"Dual basis:\n"
            f"  q1 = [{q1[0]:.3f}, {q1[1]:.3f}]\n"
            f"  q2 = [{q2[0]:.3f}, {q2[1]:.3f}]\n\n"
            f"Covariant components of v:\n"
            f"  A1 = q1(v) = {A1:.3f}\n"
            f"  A2 = q2(v) = {A2:.3f}\n\n"
            f"Parallel proj. → contravariant\n"
            f"Perp. proj. → covariant\n"
            f"(via dual basis)"
        )
        self.info.insert(tk.END, info)

if __name__ == "__main__":
    root = tk.Tk()
    app = DualBasisGUI(root)
    root.mainloop()
