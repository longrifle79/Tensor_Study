#!/usr/bin/env python3
"""
Plot axes = current primed axes.
Tick labels always show the A' components.
The physical vector appears to rotate inside a fixed plot window
(this matches the visual impression on Fleisch p.99).
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation

class RotationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Plot axes = A' coordinates")
        self.root.geometry("1000x800")

        self.Ax = tk.DoubleVar(value=5.0)
        self.Ay = tk.DoubleVar(value=3.0)
        self.angle_deg = tk.DoubleVar(value=150.0)

        self.setup_controls()
        self.setup_plot()
        self.anim = None

    def setup_controls(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(frame, text="Ax:").grid(row=0, column=0, padx=5)
        ttk.Entry(frame, textvariable=self.Ax, width=10).grid(row=0, column=1, padx=5)

        ttk.Label(frame, text="Ay:").grid(row=0, column=2, padx=5)
        ttk.Entry(frame, textvariable=self.Ay, width=10).grid(row=0, column=3, padx=5)

        ttk.Label(frame, text="Rotation (deg, CCW):").grid(row=0, column=4, padx=5)
        ttk.Entry(frame, textvariable=self.angle_deg, width=10).grid(row=0, column=5, padx=5)

        ttk.Button(frame, text="Animate Rotation", command=self.start_animation).grid(
            row=0, column=6, padx=15
        )
        ttk.Button(frame, text="Reset", command=self.reset).grid(row=0, column=7, padx=5)

        self.status = ttk.Label(
            frame,
            text="Plot x/y axes are always the current x'/y' — tick labels = A' components."
        )
        self.status.grid(row=1, column=0, columnspan=8, pady=5)

    def setup_plot(self):
        self.fig, self.ax = plt.subplots(figsize=(8.2, 7.2))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        self.draw_initial()

    def draw_initial(self):
        self.ax.clear()
        self.ax.set_aspect("equal")
        self.ax.set_facecolor("#fafafa")
        self.ax.grid(True, alpha=0.4)
        self.ax.axhline(0, color="k", lw=0.6)
        self.ax.axvline(0, color="k", lw=0.6)

        Ax = self.Ax.get()
        Ay = self.Ay.get()
        self.limit = max(abs(Ax), abs(Ay), 1.0) * 1.8
        self.ax.set_xlim(-self.limit, self.limit)
        self.ax.set_ylim(-self.limit, self.limit)
        self.ax.set_xlabel(r"$x'$  (current)")
        self.ax.set_ylabel(r"$y'$  (current)")
        self.ax.set_title("Plot frame = rotating coordinate system\n"
                          "Tick labels match A' components")

        # Artists (all drawn in the primed frame)
        self.A_arrow = self.ax.annotate(
            "", xy=(0, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="blue", lw=3.0), zorder=12
        )
        self.A_label = self.ax.text(0, 0, "A", color="blue", fontsize=14, fontweight="bold")

        # Original components expressed in the current frame (gray)
        self.orig_x = self.ax.annotate(
            "", xy=(0, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="gray", lw=1.5, linestyle="--"), zorder=6
        )
        self.orig_y = self.ax.annotate(
            "", xy=(0, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="gray", lw=1.5, linestyle="--"), zorder=6
        )

        # New components (green) — always along the plot axes
        self.new_x = self.ax.annotate(
            "", xy=(0, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="green", lw=2.2), zorder=9
        )
        self.new_y = self.ax.annotate(
            "", xy=(0, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="green", lw=2.2), zorder=9
        )
        self.new_x_lbl = self.ax.text(0, 0, "A'x", color="green", fontsize=11)
        self.new_y_lbl = self.ax.text(0, 0, "A'y", color="green", fontsize=11)

        # Original unit vectors as seen in the current frame
        self.i_arrow = self.ax.annotate(
            "", xy=(0, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="black", lw=1.6), zorder=5
        )
        self.j_arrow = self.ax.annotate(
            "", xy=(0, 0), xytext=(0, 0),
            arrowprops=dict(arrowstyle="->", color="black", lw=1.6), zorder=5
        )
        self.i_lbl = self.ax.text(0, 0, r"$\hat{\imath}$", fontsize=12)
        self.j_lbl = self.ax.text(0, 0, r"$\hat{\jmath}$", fontsize=12)

        self.comp_text = self.ax.text(
            0.02, 0.97, "", transform=self.ax.transAxes,
            fontsize=10.5, verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor="wheat", alpha=0.92)
        )

        self.update_frame(0.0)
        self.canvas.draw()

    def update_frame(self, theta_deg):
        theta = np.deg2rad(theta_deg)
        c, s = np.cos(theta), np.sin(theta)
        Ax = self.Ax.get()
        Ay = self.Ay.get()

        # Components in the primed frame (these are the numbers on the axes)
        Apx = Ax * c + Ay * s
        Apy = -Ax * s + Ay * c

        # In the primed frame the vector tip is simply at (Apx, Apy)
        self.A_arrow.xy = (Apx, Apy)
        self.A_label.set_position((Apx * 1.06, Apy * 1.06))

        # Green component arrows — always axis-aligned
        self.new_x.xy = (Apx, 0)
        self.new_y.xytext = (Apx, 0)
        self.new_y.xy = (Apx, Apy)
        self.new_x_lbl.set_position((Apx * 0.5, -0.25))
        self.new_y_lbl.set_position((Apx + 0.25, Apy * 0.5))

        # Original unit vectors as they appear in the primed frame
        # (they are rotated by -θ relative to the plot)
        ul = 1.4
        # î in primed coords: (cosθ, -sinθ)
        self.i_arrow.xy = (ul * c, -ul * s)
        self.i_lbl.set_position((ul * c + 0.15, -ul * s + 0.1))
        # ĵ in primed coords: (sinθ, cosθ)
        self.j_arrow.xy = (ul * s, ul * c)
        self.j_lbl.set_position((ul * s + 0.1, ul * c + 0.15))

        # Original component arrows expressed in the primed frame
        # Ax * î + Ay * ĵ
        ox = Ax * c + Ay * s   # same as Apx
        oy = -Ax * s + Ay * c  # same as Apy
        # For visual clarity we still draw them as the path along original directions
        # (optional; the green ones already show the new components)
        self.orig_x.xy = (Ax * c, -Ax * s)
        self.orig_y.xytext = (Ax * c, -Ax * s)
        self.orig_y.xy = (ox, oy)

        self.comp_text.set_text(
            f"θ = {theta_deg:.1f}°\n"
            f"A'x = {Apx:.3f}   ← matches x-axis\n"
            f"A'y = {Apy:.3f}   ← matches y-axis\n\n"
            f"Plot frame is the rotating system"
        )

        # Keep limits large enough
        lim = max(abs(Apx), abs(Apy), 1.0) * 1.6
        self.ax.set_xlim(-lim, lim)
        self.ax.set_ylim(-lim, lim)

    def start_animation(self):
        try:
            target = float(self.angle_deg.get())
        except ValueError:
            messagebox.showerror("Input Error", "Enter a valid angle.")
            return

        if self.anim is not None:
            self.anim.event_source.stop()
            self.anim = None

        self.status.config(text="Animating — watch the tick labels stay matched to A' …")

        n_frames = max(70, int(abs(target)))
        angles = np.linspace(0, target, n_frames)

        def update(frame):
            self.update_frame(angles[frame])
            if frame == n_frames - 1:
                self.status.config(text="Done. Side numbers = A' components.")
            return []

        self.anim = FuncAnimation(
            self.fig, update, frames=n_frames,
            interval=25, blit=False, repeat=False
        )
        self.canvas.draw()

    def reset(self):
        if self.anim is not None:
            self.anim.event_source.stop()
            self.anim = None
        self.Ax.set(5.0)
        self.Ay.set(3.0)
        self.angle_deg.set(150.0)
        self.draw_initial()
        self.status.config(text="Reset.")


if __name__ == "__main__":
    root = tk.Tk()
    app = RotationGUI(root)
    root.mainloop()
