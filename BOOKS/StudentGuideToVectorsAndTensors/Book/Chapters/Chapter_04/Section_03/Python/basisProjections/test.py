import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class NonOrthogonalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Non-Orthogonal Projections – Fleisch Section 4.4")
        self.root.geometry("1200x750")

        self.vector = np.array([3.5, 2.0])
        self.angle_deg = 55.0

        # Controls
        control_frame = ttk.Frame(root)
        control_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=5)

        ttk.Label(control_frame, text="Angle between axes (°):").pack(side=tk.LEFT)
        self.angle_var = tk.DoubleVar(value=self.angle_deg)
        ttk.Scale(control_frame, from_=30, to=150, variable=self.angle_var,
                  orient=tk.HORIZONTAL, length=350, command=self.update).pack(side=tk.LEFT, padx=5)
        self.angle_label = ttk.Label(control_frame, text=f"{self.angle_deg:.0f}°")
        self.angle_label.pack(side=tk.LEFT, padx=5)

        ttk.Button(control_frame, text="Reset Vector", command=self.reset_vector).pack(side=tk.LEFT, padx=20)

        # Figure
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(12, 6.5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.update()

    def reset_vector(self):
        self.vector = np.array([3.5, 2.0])
        self.update()

    def get_basis(self, angle_rad):
        e1 = np.array([1.0, 0.0])
        e2 = np.array([np.cos(angle_rad), np.sin(angle_rad)])
        return e1, e2

    def parallel_projections(self, v, e1, e2):
        M = np.column_stack((e1, e2))
        return np.linalg.solve(M, v)

    def update(self, event=None):
        angle_deg = self.angle_var.get()
        self.angle_label.config(text=f"{angle_deg:.0f}°")
        angle_rad = np.deg2rad(angle_deg)

        e1, e2 = self.get_basis(angle_rad)
        v = self.vector

        self.ax1.clear()
        self.ax2.clear()

        # ========== LEFT: Parallel (Contravariant) ==========
        self.ax1.set_title("Parallel Projections → Contravariant Components\n"
                           r"$\vec{A} = A^1 \vec{e}_1 + A^2 \vec{e}_2$  (these DO add up)",
                           fontsize=11, color='darkgreen', pad=10)
        self.ax1.set_aspect('equal')
        self.ax1.grid(True, alpha=0.3)
        self.ax1.set_xlim(-0.5, 5.5)
        self.ax1.set_ylim(-0.5, 4.5)

        # Basis vectors
        self.ax1.annotate('', xy=e1*2.2, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='blue', lw=2))
        self.ax1.annotate('', xy=e2*2.2, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='blue', lw=2))
        self.ax1.text(e1[0]*2.3, e1[1]*2.3, r'$\vec{e}_1$', color='blue', fontsize=13, fontweight='bold')
        self.ax1.text(e2[0]*2.3, e2[1]*2.3, r'$\vec{e}_2$', color='blue', fontsize=13, fontweight='bold')

        # Vector A
        self.ax1.annotate('', xy=v, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='black', lw=2.5))
        self.ax1.text(v[0]+0.15, v[1]+0.15, r'$\vec{A}$', fontsize=14, fontweight='bold')

        # Parallel components
        comps = self.parallel_projections(v, e1, e2)
        p1 = comps[0] * e1
        p2 = comps[1] * e2

        self.ax1.annotate('', xy=p1, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='red', lw=1.8, linestyle='--'))
        self.ax1.annotate('', xy=p1+p2, xytext=p1,
                          arrowprops=dict(arrowstyle='->', color='orange', lw=1.8, linestyle='--'))

        self.ax1.text(p1[0]/2 - 0.4, p1[1]/2 - 0.3,
                      f'Parallel proj.\n$A^1 \\approx {comps[0]:.2f}$', color='red', fontsize=9,
                      bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
        self.ax1.text(p1[0] + p2[0]/2 + 0.1, p1[1] + p2[1]/2 + 0.2,
                      f'Parallel proj.\n$A^2 \\approx {comps[1]:.2f}$', color='darkorange', fontsize=9,
                      bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))

        self.ax1.text(0.2, 4.0, "These components\nreconstruct $\\vec{A}$", 
                      fontsize=9, color='darkgreen',
                      bbox=dict(boxstyle="round", facecolor="lightgreen", alpha=0.6))

        # ========== RIGHT: Perpendicular (Covariant) ==========
        self.ax2.set_title("Perpendicular Projections → Covariant Components\n"
                           "These do NOT reconstruct $\\vec{A}$ with original basis $\\vec{e}_1, \\vec{e}_2$",
                           fontsize=11, color='darkred', pad=10)
        self.ax2.set_aspect('equal')
        self.ax2.grid(True, alpha=0.3)
        self.ax2.set_xlim(-0.5, 5.5)
        self.ax2.set_ylim(-0.5, 4.5)

        # Basis vectors
        self.ax2.annotate('', xy=e1*2.2, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='blue', lw=2))
        self.ax2.annotate('', xy=e2*2.2, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='blue', lw=2))
        self.ax2.text(e1[0]*2.3, e1[1]*2.3, r'$\vec{e}_1$', color='blue', fontsize=13, fontweight='bold')
        self.ax2.text(e2[0]*2.3, e2[1]*2.3, r'$\vec{e}_2$', color='blue', fontsize=13, fontweight='bold')

        # Vector A
        self.ax2.annotate('', xy=v, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='black', lw=2.5))
        self.ax2.text(v[0]+0.15, v[1]+0.15, r'$\vec{A}$', fontsize=14, fontweight='bold')

        # Perpendicular directions (visual)
        n1 = np.array([-e2[1], e2[0]]); n1 /= np.linalg.norm(n1)
        n2 = np.array([-e1[1], e1[0]]); n2 /= np.linalg.norm(n2)
        perp1 = np.dot(v, n1) * n1 * 0.8
        perp2 = np.dot(v, n2) * n2 * 0.8

        self.ax2.annotate('', xy=perp1, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='purple', lw=1.8, linestyle=':'))
        self.ax2.annotate('', xy=perp2, xytext=(0,0),
                          arrowprops=dict(arrowstyle='->', color='magenta', lw=1.8, linestyle=':'))

        self.ax2.text(perp1[0]*0.6 - 0.3, perp1[1]*0.6 - 0.4,
                      "Perp. proj.\n(covariant $A_1$)", color='purple', fontsize=8,
                      bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.8))
        self.ax2.text(perp2[0]*0.6 + 0.1, perp2[1]*0.6 + 0.2,
                      "Perp. proj.\n(covariant $A_2$)", color='magenta', fontsize=8,
                      bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.8))

        self.ax2.text(0.2, 4.0, "These do NOT reconstruct\n$\\vec{A}$ using $\\vec{e}_1, \\vec{e}_2$\n"
                      "(need dual basis instead)", 
                      fontsize=9, color='darkred',
                      bbox=dict(boxstyle="round", facecolor="mistyrose", alpha=0.7))

        self.fig.tight_layout()
        self.canvas.draw()

if __name__ == "__main__":
    root = tk.Tk()
    app = NonOrthogonalGUI(root)
    root.mainloop()