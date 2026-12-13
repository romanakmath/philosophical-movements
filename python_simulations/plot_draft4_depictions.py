"""Vector SVG + high-DPI PNG depiction generator for phil_movements_draft4.tex.

Reads python_simulations/draft4_sim_data.json (produced by sim_draft4_decision_forming.py)
and produces (using only Python 3 stdlib + Pillow):
  1. Standalone vector SVG + 2x-supersampled antialiased PNG figures in
     python_simulations/figures/:
       - fig1_wald_logit_latency.{png,svg}
       - fig2_subconscious_incubation.{png,svg}
       - fig3_coupled_character_anticipation.{png,svg}
       - fig4_util_optimum_and_bridges.{png,svg}
       - fig5_stream_of_consciousness.{png,svg}
  2. Exact PGFPlots coordinate macros in python_simulations/draft4_plot_coords.tex
     for seamless embedding inside Arxiv-main-scripts/phil_movements_draft4.tex.
"""

import json
import math
import os
from PIL import Image, ImageDraw, ImageFont


# ==============================================================================
# Lightweight Dual SVG + 2x-Supersampled PIL Canvas
# ==============================================================================

def load_font(size):
    candidates = [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Arial Unicode.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()


def hex_to_rgba(color, alpha=255):
    c = color.lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return (r, g, b, alpha)


class DualCanvas:
    """Draws cleanly to both an SVG string list and a 2x-supersampled PIL RGBA image."""

    def __init__(self, width=1360, height=540, bg="#FFFFFF"):
        self.w = width
        self.h = height
        self.scale = 2
        self.img = Image.new("RGB", (width * self.scale, height * self.scale), hex_to_rgba(bg)[:3])
        self.draw = ImageDraw.Draw(self.img, "RGBA")
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" style="background:{bg};font-family:Helvetica Neue,Helvetica,Arial,sans-serif;">'
        ]
        self._fonts = {}

    def font(self, size):
        if size not in self._fonts:
            self._fonts[size] = load_font(int(round(size * self.scale)))
        return self._fonts[size]

    def rect(self, x1, y1, x2, y2, fill=None, stroke=None, stroke_w=1.0, alpha=1.0):
        s = self.scale
        a_byte = int(round(alpha * 255))
        f_rgba = hex_to_rgba(fill, a_byte) if fill else None
        s_rgba = hex_to_rgba(stroke, 255) if stroke else None
        self.draw.rectangle([x1 * s, y1 * s, x2 * s, y2 * s], fill=f_rgba, outline=s_rgba, width=max(1, int(round(stroke_w * s))))
        f_attr = f'fill="{fill}" fill-opacity="{alpha:.3f}"' if fill else 'fill="none"'
        s_attr = f'stroke="{stroke}" stroke-width="{stroke_w:.2f}"' if stroke else 'stroke="none"'
        self.svg.append(f'<rect x="{x1:.2f}" y="{y1:.2f}" width="{max(0.0, x2 - x1):.2f}" height="{max(0.0, y2 - y1):.2f}" {f_attr} {s_attr}/>')

    def line(self, x1, y1, x2, y2, color="#000000", width=1.5, dash=None, alpha=1.0):
        s = self.scale
        rgba = hex_to_rgba(color, int(round(alpha * 255)))
        if dash is None:
            self.draw.line([(x1 * s, y1 * s), (x2 * s, y2 * s)], fill=rgba, width=max(1, int(round(width * s))))
        else:
            dx, dy = x2 - x1, y2 - y1
            dist = math.hypot(dx, dy)
            if dist > 1e-6:
                ux, uy = dx / dist, dy / dist
                pos = 0.0
                on = True
                idx = 0
                while pos < dist:
                    seg = dash[idx % len(dash)]
                    nxt = min(dist, pos + seg)
                    if on:
                        self.draw.line(
                            [((x1 + ux * pos) * s, (y1 + uy * pos) * s),
                             ((x1 + ux * nxt) * s, (y1 + uy * nxt) * s)],
                            fill=rgba, width=max(1, int(round(width * s)))
                        )
                    pos = nxt
                    on = not on
                    idx += 1
        d_attr = f' stroke-dasharray="{",".join(str(d) for d in dash)}"' if dash else ""
        self.svg.append(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{color}" stroke-width="{width:.2f}" stroke-opacity="{alpha:.3f}"{d_attr}/>'
        )

    def polyline(self, pts, color="#000000", width=2.0, dash=None, alpha=1.0):
        if len(pts) < 2:
            return
        if dash is None:
            s = self.scale
            rgba = hex_to_rgba(color, int(round(alpha * 255)))
            s_pts = [(x * s, y * s) for x, y in pts]
            self.draw.line(s_pts, fill=rgba, width=max(1, int(round(width * s))), joint="curve")
        else:
            # Walk along polyline segments smoothly
            for i in range(len(pts) - 1):
                self.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], color=color, width=width, dash=dash, alpha=alpha)
                # Remove duplicate SVG lines if we emit one SVG polyline below
            # Clean SVG single polyline:
            del self.svg[-(len(pts) - 1):]
        d_attr = f' stroke-dasharray="{",".join(str(d) for d in dash)}"' if dash else ""
        p_str = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.svg.append(
            f'<polyline points="{p_str}" fill="none" stroke="{color}" stroke-width="{width:.2f}" '
            f'stroke-opacity="{alpha:.3f}" stroke-linejoin="round" stroke-linecap="round"{d_attr}/>'
        )

    def polygon(self, pts, fill="#2563EB", alpha=0.20):
        if len(pts) < 3:
            return
        s = self.scale
        s_pts = [(x * s, y * s) for x, y in pts]
        self.draw.polygon(s_pts, fill=hex_to_rgba(fill, int(round(alpha * 255))))
        p_str = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.svg.append(f'<polygon points="{p_str}" fill="{fill}" fill-opacity="{alpha:.3f}" stroke="none"/>')

    def circle(self, cx, cy, r, fill="#000000", stroke=None, stroke_w=1.2, alpha=1.0):
        s = self.scale
        f_rgba = hex_to_rgba(fill, int(round(alpha * 255))) if fill else None
        s_rgba = hex_to_rgba(stroke, 255) if stroke else None
        self.draw.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s],
                          fill=f_rgba, outline=s_rgba, width=max(1, int(round(stroke_w * s))))
        f_attr = f'fill="{fill}" fill-opacity="{alpha:.3f}"' if fill else 'fill="none"'
        s_attr = f'stroke="{stroke}" stroke-width="{stroke_w:.2f}"' if stroke else ""
        self.svg.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" {f_attr} {s_attr}/>')

    def text(self, x, y, txt, size=13, color="#1F2937", anchor="nw", bold=False, rotate=0):
        s = self.scale
        fnt = self.font(size)
        bbox = self.draw.textbbox((0, 0), txt, font=fnt)
        tw, th = (bbox[2] - bbox[0]) / s, (bbox[3] - bbox[1]) / s
        if rotate == 90:
            # Render onto a small transparent patch, rotate 90 deg CCW, paste centered at (x, y)
            pw = max(4, int(math.ceil((tw + 8) * s)))
            ph = max(4, int(math.ceil((th + 10) * s)))
            patch = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            pdraw = ImageDraw.Draw(patch)
            pdraw.text((4 * s, 3 * s), txt, font=fnt, fill=hex_to_rgba(color))
            rot = patch.rotate(90, expand=True)
            px = int(round(x * s - rot.width / 2.0))
            py = int(round(y * s - rot.height / 2.0))
            self.img.paste(rot, (px, py), rot)
            safe_txt = txt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            self.svg.append(
                f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
                f'text-anchor="middle" dominant-baseline="central" transform="rotate(-90 {x:.2f} {y:.2f})">{safe_txt}</text>'
            )
            return
        px, py = x, y
        svg_anchor = "start"
        if anchor in ("n", "center", "s"):
            px -= tw / 2.0
            svg_anchor = "middle"
        elif anchor in ("ne", "e", "se"):
            px -= tw
            svg_anchor = "end"
        if anchor in ("w", "center", "e"):
            py -= th / 2.0
        elif anchor in ("sw", "s", "se"):
            py -= th
        self.draw.text((px * s, py * s), txt, font=fnt, fill=hex_to_rgba(color))
        svg_y = py + th * 0.82
        svg_x = x
        wt = ' font-weight="600"' if bold else ""
        safe_txt = txt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.svg.append(
            f'<text x="{svg_x:.2f}" y="{svg_y:.2f}" font-size="{size}" fill="{color}" '
            f'text-anchor="{svg_anchor}"{wt}>{safe_txt}</text>'
        )

    def save(self, base_path_no_ext):
        svg_path = base_path_no_ext + ".svg"
        png_path = base_path_no_ext + ".png"
        with open(svg_path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.svg + ["</svg>\n"]))
        out_img = self.img.resize((self.w, self.h), Image.Resampling.LANCZOS)
        out_img.save(png_path, dpi=(220, 220))
        return png_path, svg_path


class Axes:
    """Clean 2D plot box helper with ticks, gridlines, labels, and legend."""

    def __init__(self, canvas, x0, y0, w, h, xlim, ylim, title="", xlabel="", ylabel="",
                 xticks=None, yticks=None):
        self.c = canvas
        self.x0, self.y0, self.w, self.h = x0, y0, w, h
        self.xmin, self.xmax = xlim
        self.ymin, self.ymax = ylim
        self.title = title
        self.xlabel = xlabel
        self.ylabel = ylabel
        self.xticks = xticks or []
        self.yticks = yticks or []
        self._draw_frame()

    def map_x(self, x):
        return self.x0 + ((x - self.xmin) / (self.xmax - self.xmin)) * self.w

    def map_y(self, y):
        return self.y0 + self.h - ((y - self.ymin) / (self.ymax - self.ymin)) * self.h

    def map_pts(self, xs, ys):
        pts = []
        for x, y in zip(xs, ys):
            xc = min(self.xmax, max(self.xmin, x))
            yc = min(self.ymax, max(self.ymin, y))
            pts.append((self.map_x(xc), self.map_y(yc)))
        return pts

    def _draw_frame(self):
        self.c.rect(self.x0, self.y0, self.x0 + self.w, self.y0 + self.h, fill="#FAFBFC", stroke="#CBD5E1", stroke_w=1.1)
        for xt in self.xticks:
            px = self.map_x(xt)
            self.c.line(px, self.y0, px, self.y0 + self.h, color="#E2E8F0", width=0.9)
            self.c.line(px, self.y0 + self.h, px, self.y0 + self.h + 4, color="#64748B", width=1.0)
            lbl = f"{xt:g}"
            self.c.text(px, self.y0 + self.h + 8, lbl, size=11, color="#475569", anchor="n")
        for yt in self.yticks:
            py = self.map_y(yt)
            self.c.line(self.x0, py, self.x0 + self.w, py, color="#E2E8F0", width=0.9)
            self.c.line(self.x0 - 4, py, self.x0, py, color="#64748B", width=1.0)
            lbl = f"{yt:g}"
            self.c.text(self.x0 - 8, py, lbl, size=11, color="#475569", anchor="e")
        if self.title:
            self.c.text(self.x0 + self.w / 2.0, self.y0 - 30, self.title, size=14, color="#0F172A", anchor="n", bold=True)
        if self.xlabel:
            self.c.text(self.x0 + self.w / 2.0, self.y0 + self.h + 30, self.xlabel, size=12, color="#334155", anchor="n")
        if self.ylabel:
            self.c.text(self.x0 - 48, self.y0 + self.h / 2.0, self.ylabel, size=12, color="#334155", rotate=90)

    def plot(self, xs, ys, color="#1D4ED8", width=2.2, dash=None, alpha=1.0):
        self.c.polyline(self.map_pts(xs, ys), color=color, width=width, dash=dash, alpha=alpha)

    def fill_between(self, xs, y_lo, y_hi, color="#1D4ED8", alpha=0.18):
        p_hi = self.map_pts(xs, y_hi)
        p_lo = list(reversed(self.map_pts(xs, y_lo)))
        self.c.polygon(p_hi + p_lo, fill=color, alpha=alpha)

    def vline(self, x, color="#94A3B8", width=1.3, dash=(5, 4)):
        px = self.map_x(x)
        self.c.line(px, self.y0, px, self.y0 + self.h, color=color, width=width, dash=dash)

    def hline(self, y, color="#94A3B8", width=1.3, dash=(5, 4)):
        py = self.map_y(y)
        self.c.line(self.x0, py, self.x0 + self.w, py, color=color, width=width, dash=dash)

    def legend(self, items, loc="ne", width=220):
        # items: list of (label, color, dash_or_None)
        pad_x, pad_y, row_h = 10, 8, 19
        box_h = pad_y * 2 + len(items) * row_h - 4
        if loc == "ne":
            lx = self.x0 + self.w - width - 10
            ly = self.y0 + 10
        elif loc == "nw":
            lx = self.x0 + 10
            ly = self.y0 + 10
        elif loc == "se":
            lx = self.x0 + self.w - width - 10
            ly = self.y0 + self.h - box_h - 10
        else:
            lx = self.x0 + 10
            ly = self.y0 + self.h - box_h - 10
        self.c.rect(lx, ly, lx + width, ly + box_h, fill="#FFFFFF", stroke="#CBD5E1", stroke_w=0.9, alpha=0.92)
        for i, (lbl, col, dsh) in enumerate(items):
            ry = ly + pad_y + i * row_h + 6
            self.c.line(lx + 10, ry, lx + 30, ry, color=col, width=2.4, dash=dsh)
            self.c.text(lx + 37, ry, lbl, size=11, color="#1E293B", anchor="w")


# ==============================================================================
# Build the 4 Depictions & Export PGFPlots Coordinates
# ==============================================================================

def plot_fig1_wald_logit(data, out_dir):
    c1 = data["check1_wald"]
    canv = DualCanvas(1360, 530)

    # Panel (a): Two-barrier latency densities vs matched Exponential (with inset for sharp Rush peak)
    axL = Axes(
        canv, 80, 58, 555, 395,
        xlim=(0.0, 6.0), ylim=(0.0, 0.90),
        title="(a) First-Passage Latency Density vs. Memoryless Exponential",
        xlabel="Deliberation duration (yr)", ylabel="Probability Density",
        xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 0.2, 0.4, 0.6, 0.8]
    )
    for name, col in [("Balanced", "#1D4ED8"), ("Deliberate", "#0F766E")]:
        curve = c1["latency_curves"][name]
        for b in curve["hist"]:
            if b["x"] <= 5.9:
                x1 = axL.map_x(max(0.0, b["x"] - 0.125))
                x2 = axL.map_x(min(6.0, b["x"] + 0.125))
                y1 = axL.map_y(min(0.90, b["y"]))
                y2 = axL.map_y(0.0)
                canv.rect(x1, y1, x2, y2, fill=col, stroke=None, alpha=0.14)
        axL.plot(curve["t_grid"], curve["exact_dens"], color=col, width=2.4)
    bal = c1["latency_curves"]["Balanced"]
    axL.plot(bal["t_grid"], bal["exp_dens"], color="#64748B", width=2.0, dash=(6, 4))
    axL.legend([
        ("Balanced (theta=0.90, E=1.36y)", "#1D4ED8", None),
        ("Deliberate (theta=1.50, E=2.93y)", "#0F766E", None),
        ("Poisson Exp. (matched E=1.36y)", "#64748B", (6, 4)),
        ("Inset: Rush (theta=0.35, E=0.24y)", "#DC2626", None),
    ], loc="ne", width=250)

    # Clean inset box for Rush peak (3.72 at t=0.10)
    ax_in = Axes(
        canv, 385, 175, 225, 130,
        xlim=(0.0, 2.5), ylim=(0.0, 4.0),
        title="", xlabel="", ylabel="",
        xticks=[0, 1, 2], yticks=[0, 2, 4]
    )
    canv.text(385 + 112.5, 178, "Full Scale: Rush Peak (3.72)", size=10, color="#991B1B", anchor="n", bold=True)
    for name, col in [("Rush", "#DC2626"), ("Balanced", "#1D4ED8"), ("Deliberate", "#0F766E")]:
        crv = c1["latency_curves"][name]
        xs_i = [t for t in crv["t_grid"] if t <= 2.51]
        ys_i = crv["exact_dens"][:len(xs_i)]
        ax_in.plot(xs_i, ys_i, color=col, width=2.0)

    # Panel (b): Exact Wald-Logit Equivalence
    axR = Axes(
        canv, 745, 58, 555, 395,
        xlim=(-1.2, 1.2), ylim=(0.0, 1.03),
        title="(b) Wald-Logit Choice Probability Equivalence",
        xlabel="Subconscious drift mu_D (moral signal)", ylabel="P(hit +theta first)",
        xticks=[-1.2, -0.6, 0.0, 0.6, 1.2], yticks=[0.0, 0.25, 0.50, 0.75, 1.0]
    )
    axR.hline(0.5, color="#CBD5E1", width=1.1, dash=(4, 4))
    axR.vline(0.0, color="#CBD5E1", width=1.1, dash=(4, 4))
    axR.plot(c1["mu_grid"], c1["logit_curves"]["theta_0.35"], color="#DC2626", width=2.3, dash=(6, 3))
    axR.plot(c1["mu_grid"], c1["logit_curves"]["theta_0.90"], color="#1D4ED8", width=2.5)
    axR.plot(c1["mu_grid"], c1["logit_curves"]["theta_1.50"], color="#0F766E", width=2.5)
    # Plot exact MC verification markers from summary
    for row in c1["summary"]:
        col = "#1D4ED8" if row["theta"] == 0.90 else ("#DC2626" if row["theta"] == 0.35 else "#0F766E")
        canv.circle(axR.map_x(row["mu_d"]), axR.map_y(row["p_mc"]), 4.5, fill=col, stroke="#FFFFFF", stroke_w=1.2)
    axR.legend([
        ("theta = 0.35 (Rush / shallow)", "#DC2626", (6, 3)),
        ("theta = 0.90 (Balanced)", "#1D4ED8", None),
        ("theta = 1.50 (Deep deliberation)", "#0F766E", None),
        ("Dots: 10k MC verification", "#334155", None),
    ], loc="nw", width=230)

    return canv.save(os.path.join(out_dir, "fig1_wald_logit_latency"))


def plot_fig2_subconscious_incubation(data, out_dir):
    c2 = data["check2_incubation"]
    ser = c2["series"]
    ts = [r["t"] for r in ser]
    canv = DualCanvas(1360, 520)

    # Panel (a): Inner Deliberation State D_t
    axL = Axes(
        canv, 80, 58, 555, 395,
        xlim=(0.0, 6.0), ylim=(-0.65, 1.95),
        title="(a) Inner Decision Formation D_t (Silent Gestation vs. Rush)",
        xlabel="Time t (years)", ylabel="Latent Deliberation D_t",
        xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[-0.5, 0.0, 0.5, 1.0, 1.5]
    )
    axL.hline(0.0, color="#CBD5E1", width=1.0, dash=(4, 4))
    axL.hline(c2["theta_rush"], color="#F97316", width=1.2, dash=(4, 4))
    axL.hline(-c2["theta_rush"], color="#F97316", width=1.2, dash=(4, 4))
    axL.plot(ts, [r["theta_plus"] for r in ser], color="#991B1B", width=2.0, dash=(6, 4))
    axL.plot(ts, [r["D_rush"] for r in ser], color="#EA580C", width=1.6, dash=(3, 2), alpha=0.85)
    axL.plot(ts, [r["D_inc"] for r in ser], color="#1D4ED8", width=2.6)
    axL.vline(c2["tau_inc"], color="#1D4ED8", width=1.4, dash=(4, 3))
    canv.text(axL.map_x(c2["tau_inc"] + 0.12), axL.map_y(1.75), f"Crossing tau_1 = {c2['tau_inc']:.2f}y", size=11, color="#1D4ED8", anchor="nw", bold=True)
    canv.text(axL.map_x(1.6), axL.map_y(1.22), "Simmering below threshold", size=11, color="#1E3A8A", anchor="n")
    axL.legend([
        ("Incubated D_t (leaky OU)", "#1D4ED8", None),
        ("Decision threshold theta_+(t)", "#991B1B", (6, 4)),
        ("Rush D_t (theta=0.35)", "#EA580C", (3, 2)),
    ], loc="se", width=215)

    # Panel (b): Outer Observed Character C_t^obs
    axR = Axes(
        canv, 745, 58, 555, 395,
        xlim=(0.0, 6.0), ylim=(-0.2, 3.45),
        title="(b) Outward Character C_t^obs (Why Decisions Seem Sudden)",
        xlabel="Time t (years)", ylabel="Observed Character C_t",
        xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    )
    axR.vline(c2["tau_inc"], color="#1D4ED8", width=1.4, dash=(4, 3))
    axR.plot(ts, [r["C_rush"] for r in ser], color="#EA580C", width=2.0, dash=(5, 3))
    axR.plot(ts, [r["C_inc"] for r in ser], color="#1D4ED8", width=2.7)
    canv.text(axR.map_x(1.8), axR.map_y(0.55), "Smooth C^1 during silent incubation", size=11, color="#1E3A8A", anchor="n")
    canv.text(axR.map_x(c2["tau_inc"] + 0.12), axR.map_y(1.55), "Cadlag jump at tau_1", size=11, color="#1D4ED8", anchor="nw", bold=True)
    axR.legend([
        ("Incubated life C_t (1 deliberate jump)", "#1D4ED8", None),
        ("Rush life C_t (8 erratic flips)", "#EA580C", (5, 3)),
    ], loc="nw", width=240)

    return canv.save(os.path.join(out_dir, "fig2_subconscious_incubation"))


def plot_fig3_coupled_and_anticipation(data, out_dir):
    c3 = data["check3_coupled"]
    tr_bal = c3["sample_balanced"]["traj"]
    tr_rush = c3["sample_rush"]["traj"]
    pre = c3["pre_cue_demo"]
    canv = DualCanvas(1360, 520)

    # Panel (a): 20-yr Coupled Character-Decision Trajectories (Balanced vs Rush)
    axL = Axes(
        canv, 80, 58, 555, 395,
        xlim=(0.0, 20.0), ylim=(-0.8, 17.5),
        title="(a) 20-Year Character-Coupled Trajectories (14 Life Dilemmas)",
        xlabel="Time t (years)", ylabel="Cumulative Score",
        xticks=[0, 4, 8, 12, 16, 20], yticks=[0, 5, 10, 15]
    )
    ts_b = [r["t"] for r in tr_bal]
    ts_r = [r["t"] for r in tr_rush]
    axL.plot(ts_b, [r["Stoic_obs"] for r in tr_bal], color="#0F766E", width=2.3)
    axL.plot(ts_b, [r["Virtue_obs"] for r in tr_bal], color="#1D4ED8", width=2.4, dash=(6, 3))
    axL.plot(ts_b, [r["Util_obs"] for r in tr_bal], color="#7C3AED", width=2.0)
    axL.plot(ts_r, [r["Virtue_obs"] for r in tr_rush], color="#DC2626", width=2.1, dash=(4, 3))
    axL.legend([
        ("Stoic (Balanced 0.85/1.05)", "#0F766E", None),
        ("Virtue (Balanced 0.85/1.05)", "#1D4ED8", (6, 3)),
        ("Util. (Balanced 0.85/1.05)", "#7C3AED", None),
        ("Virtue (Rush theta=0.30)", "#DC2626", (4, 3)),
    ], loc="nw", width=225)

    # Panel (b): Pre-decisional cue anticipation before tau_1
    p_ser = pre["series"]
    pts_t = [r["t"] for r in p_ser]
    axR = Axes(
        canv, 745, 58, 555, 395,
        xlim=(0.0, pre["tau_hit"] + 0.3), ylim=(0.0, 1.05),
        title=f"(b) Pre-Decisional Cue Anticipation (Actual Jump at tau_1 = {pre['tau_hit']:.2f}y)",
        xlabel="Time t (years)", ylabel="P(jump in next 0.5y)",
        xticks=[0, 1, 2, 3, 4, 5, 6], yticks=[0.0, 0.25, 0.50, 0.75, 1.0]
    )
    axR.vline(pre["tau_hit"], color="#1D4ED8", width=1.4, dash=(4, 3))
    axR.plot(pts_t, [r["p_poisson_05"] for r in p_ser], color="#64748B", width=1.9, dash=(6, 4))
    axR.plot(pts_t, [r["D_hat"] / pre["theta"] for r in p_ser], color="#0F766E", width=1.8, dash=(3, 3))
    axR.plot(pts_t, [r["p_hit_05"] for r in p_ser], color="#1D4ED8", width=2.7)
    axR.legend([
        ("Cue-Filtered P(tau_1 <= t+0.5y)", "#1D4ED8", None),
        ("Normalized Filtered D_hat/theta", "#0F766E", (3, 3)),
        ("Blind Constant-Poisson Baseline", "#64748B", (6, 4)),
    ], loc="nw", width=240)

    return canv.save(os.path.join(out_dir, "fig3_coupled_character_anticipation"))


def plot_fig4_util_and_bridges(data, out_dir):
    c4 = data["check4_util_bridges"]
    canv = DualCanvas(1360, 520)

    # Panel (a): Utilitarian speed-accuracy optimal threshold theta*_Util
    axL = Axes(
        canv, 80, 58, 555, 395,
        xlim=(0.0, 2.5), ylim=(-0.6, 1.3),
        title="(a) Utilitarian Speed-Accuracy Optimal Threshold theta*_Util",
        xlabel="Decision threshold theta", ylabel="Net Utilitarian Payoff V(theta)",
        xticks=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5], yticks=[-0.5, 0.0, 0.5, 1.0]
    )
    axL.hline(0.0, color="#CBD5E1", width=1.0, dash=(4, 4))
    hi = c4["opt_results"]["High-Urgency (c=0.40)"]
    lo = c4["opt_results"]["Low-Urgency (c=0.10)"]
    axL.plot(c4["th_grid"], lo["vals"], color="#0F766E", width=2.5)
    axL.plot(c4["th_grid"], hi["vals"], color="#DC2626", width=2.5)
    canv.circle(axL.map_x(lo["theta_star"]), axL.map_y(lo["v_star"]), 5.2, fill="#0F766E", stroke="#FFFFFF", stroke_w=1.4)
    canv.circle(axL.map_x(hi["theta_star"]), axL.map_y(hi["v_star"]), 5.2, fill="#DC2626", stroke="#FFFFFF", stroke_w=1.4)
    canv.text(axL.map_x(lo["theta_star"]), axL.map_y(lo["v_star"]) - 18, f"theta* = {lo['theta_star']:.2f}", size=11, color="#0F766E", anchor="s", bold=True)
    canv.text(axL.map_x(hi["theta_star"]), axL.map_y(hi["v_star"]) - 18, f"theta* = {hi['theta_star']:.2f}", size=11, color="#DC2626", anchor="s", bold=True)
    axL.legend([
        ("Low Urgency (c=0.10/yr)", "#0F766E", None),
        ("High Urgency (c=0.40/yr)", "#DC2626", None),
    ], loc="se", width=205)

    # Panel (b): Non-Brownian Jump Bridges (X_0=0 -> X_20=5, N_20=6)
    axR = Axes(
        canv, 745, 58, 555, 395,
        xlim=(0.0, 20.0), ylim=(-1.05, 6.25),
        title="(b) Non-Brownian Bridges Pinning (0 -> 5, N_20 = 6 Acts)",
        xlabel="Time t (years)", ylabel="Cumulative Character C_t",
        xticks=[0, 5, 10, 15, 20], yticks=[-1, 0, 1, 2, 3, 4, 5, 6]
    )
    te = c4["t_eval"]
    p_lo = [m - 1.96 * s for m, s in zip(c4["pois_mean"], c4["pois_sd"])]
    p_hi = [m + 1.96 * s for m, s in zip(c4["pois_mean"], c4["pois_sd"])]
    ig_lo = [m - 1.96 * s for m, s in zip(c4["ig_mean"], c4["ig_sd"])]
    ig_hi = [m + 1.96 * s for m, s in zip(c4["ig_mean"], c4["ig_sd"])]
    axR.fill_between(te, p_lo, p_hi, color="#94A3B8", alpha=0.28)
    axR.fill_between(te, ig_lo, ig_hi, color="#3B82F6", alpha=0.25)
    axR.plot(c4["det_pts"], c4["det_mean"], color="#EA580C", width=2.0, dash=(5, 3))
    axR.plot(te, c4["pois_mean"], color="#475569", width=2.1, dash=(6, 4))
    axR.plot(te, c4["ig_mean"], color="#1D4ED8", width=2.6)
    axR.legend([
        ("IG/Wald Threshold Bridge (95%)", "#1D4ED8", None),
        ("Compound Poisson Bridge (95%)", "#475569", (6, 4)),
        ("Action-Count Bridge (known t_k)", "#EA580C", (5, 3)),
    ], loc="nw", width=240)

    return canv.save(os.path.join(out_dir, "fig4_util_optimum_and_bridges"))


def plot_fig5_stream_of_consciousness(data, out_dir):
    c5 = data["check5_stream"]
    canv = DualCanvas(1360, 540)
    ts = c5["paths"]["t"]

    # Panel (a): Shrinking-threshold stream & Bilateral Gamma pure-jump stream
    axL = Axes(
        canv, 80, 58, 555, 395,
        xlim=(0.0, 20.0), ylim=(-0.8, 8.2),
        title="(a) From Sparse Acts to Infinite Thought Stream (T = 20y)",
        xlabel="Time t (years); shared noise for threshold scaling", ylabel="Cumulative Character X_t",
        xticks=[0, 5, 10, 15, 20], yticks=[0, 2, 4, 6, 8]
    )
    axL.hline(0.0, color="#CBD5E1", width=1.0, dash=(4, 4))
    axL.plot(ts, c5["paths"]["donsker_limit"], color="#1D4ED8", width=2.4)
    axL.plot(ts, c5["paths"]["th012"], color="#0F766E", width=1.6, alpha=0.85)
    axL.plot(ts, c5["paths"]["th045"], color="#EA580C", width=2.1)
    axL.plot(ts, c5["paths"]["bilateral_gamma"], color="#7C3AED", width=2.1, dash=(5, 3))
    axL.legend([
        ("Donsker Stream Limit (theta -> 0)", "#1D4ED8", None),
        ("Dense Micro-Acts (theta=0.12)", "#0F766E", None),
        ("Rigid Steps (theta=0.45, ~37 acts)", "#EA580C", None),
        ("Bilateral Gamma Stream (sigma_c=0)", "#7C3AED", (5, 3)),
    ], loc="nw", width=235)

    # Panel (b): Mortality-Horizon Distribution X_{T_death}
    mort = c5["mortality"]
    hx = mort["hist_x"]
    hd = mort["hist_dens"]
    axR = Axes(
        canv, 745, 58, 555, 395,
        xlim=(-3.5, 31.5), ylim=(0.0, 0.092),
        title="(b) Lifetime Stream Stopped at Gompertz Death T_death",
        xlabel="Cumulative Character at Death X_{T_death}", ylabel="Probability Density",
        xticks=[0, 5, 10, 15, 20, 25, 30], yticks=[0.00, 0.02, 0.04, 0.06, 0.08]
    )
    # Draw histogram bars nicely
    bw = hx[1] - hx[0]
    for x_mid, dens in zip(hx, hd):
        if dens <= 0.0:
            continue
        x1 = axR.map_x(x_mid - 0.44 * bw)
        x2 = axR.map_x(x_mid + 0.44 * bw)
        y1 = axR.map_y(dens)
        y2 = axR.map_y(0.0)
        canv.rect(x1, y1, x2, y2, fill="#3B82F6", stroke="#1D4ED8", stroke_w=0.9, alpha=0.42)
    axR.plot(hx, hd, color="#1E3A8A", width=2.1)
    axR.vline(mort["mc_mean"], color="#DC2626", width=2.0, dash=(5, 4))
    canv.text(
        axR.map_x(mort["mc_mean"] + 0.7), axR.map_y(0.088),
        f"E[X_death]={mort['mc_mean']:.2f}, SD={mort['mc_sd']:.2f}",
        size=11, color="#991B1B", anchor="nw", bold=True
    )
    canv.text(
        axR.map_x(mort["mc_mean"] + 0.7), axR.map_y(0.080),
        f"E[T_death]={mort['e_T']:.1f}y (SD={mort['sd_T']:.1f}y)",
        size=10.5, color="#334155", anchor="nw"
    )
    return canv.save(os.path.join(out_dir, "fig5_stream_of_consciousness"))


def write_pgfplots_tex(data, out_path):
    """Export clean coordinate snippets for direct inclusion/verification in phil_movements_draft4.tex."""
    def fmt_pairs(xs, ys):
        return " ".join(f"({x:.3f},{y:.4f})" for x, y in zip(xs, ys))

    c1 = data["check1_wald"]
    c2 = data["check2_incubation"]
    c3 = data["check3_coupled"]
    c4 = data["check4_util_bridges"]

    lines = ["% Auto-generated by python_simulations/plot_draft4_depictions.py — do not hand-edit"]
    # Fig 1
    for nm in ["Rush", "Balanced", "Deliberate"]:
        crv = c1["latency_curves"][nm]
        # Subsample t_grid to <= 6.0 every 0.15 for clean TeX
        idx = [i for i, t in enumerate(crv["t_grid"]) if t <= 6.01 and i % 3 == 0]
        lines.append(f"\\newcommand{{\\figOneDens{nm}}}{{{fmt_pairs([crv['t_grid'][i] for i in idx], [crv['exact_dens'][i] for i in idx])}}}")
    bal = c1["latency_curves"]["Balanced"]
    idx = [i for i, t in enumerate(bal["t_grid"]) if t <= 6.01 and i % 3 == 0]
    lines.append(f"\\newcommand{{\\figOneExpBal}}{{{fmt_pairs([bal['t_grid'][i] for i in idx], [bal['exp_dens'][i] for i in idx])}}}")
    for key, macro in [("theta_0.35", "Rush"), ("theta_0.90", "Bal"), ("theta_1.50", "Delib")]:
        lines.append(f"\\newcommand{{\\figOneLogit{macro}}}{{{fmt_pairs(c1['mu_grid'], c1['logit_curves'][key])}}}")

    # Fig 2
    s2 = c2["series"]
    t2 = [r["t"] for r in s2]
    lines.append(f"\\newcommand{{\\figTwoDinc}}{{{fmt_pairs(t2, [r['D_inc'] for r in s2])}}}")
    lines.append(f"\\newcommand{{\\figTwoThPlus}}{{{fmt_pairs(t2, [r['theta_plus'] for r in s2])}}}")
    lines.append(f"\\newcommand{{\\figTwoDrush}}{{{fmt_pairs(t2, [r['D_rush'] for r in s2])}}}")
    lines.append(f"\\newcommand{{\\figTwoCinc}}{{{fmt_pairs(t2, [r['C_inc'] for r in s2])}}}")
    lines.append(f"\\newcommand{{\\figTwoCrush}}{{{fmt_pairs(t2, [r['C_rush'] for r in s2])}}}")

    # Fig 3
    tb = c3["sample_balanced"]["traj"]
    tr = c3["sample_rush"]["traj"]
    lines.append(f"\\newcommand{{\\figThreeBalStoic}}{{{fmt_pairs([r['t'] for r in tb], [r['Stoic_obs'] for r in tb])}}}")
    lines.append(f"\\newcommand{{\\figThreeBalVirtue}}{{{fmt_pairs([r['t'] for r in tb], [r['Virtue_obs'] for r in tb])}}}")
    lines.append(f"\\newcommand{{\\figThreeBalUtil}}{{{fmt_pairs([r['t'] for r in tb], [r['Util_obs'] for r in tb])}}}")
    lines.append(f"\\newcommand{{\\figThreeRushVirtue}}{{{fmt_pairs([r['t'] for r in tr], [r['Virtue_obs'] for r in tr])}}}")
    ps = c3["pre_cue_demo"]["series"]
    lines.append(f"\\newcommand{{\\figThreeCueProb}}{{{fmt_pairs([r['t'] for r in ps], [r['p_hit_05'] for r in ps])}}}")
    lines.append(f"\\newcommand{{\\figThreeCueDhat}}{{{fmt_pairs([r['t'] for r in ps], [r['D_hat'] / c3['pre_cue_demo']['theta'] for r in ps])}}}")
    lines.append(f"\\newcommand{{\\figThreeCuePois}}{{{fmt_pairs([r['t'] for r in ps], [r['p_poisson_05'] for r in ps])}}}")

    # Fig 4
    lines.append(f"\\newcommand{{\\figFourUtilLow}}{{{fmt_pairs(c4['th_grid'], c4['opt_results']['Low-Urgency (c=0.10)']['vals'])}}}")
    lines.append(f"\\newcommand{{\\figFourUtilHigh}}{{{fmt_pairs(c4['th_grid'], c4['opt_results']['High-Urgency (c=0.40)']['vals'])}}}")
    te = c4["t_eval"]
    lines.append(f"\\newcommand{{\\figFourIGMean}}{{{fmt_pairs(te, c4['ig_mean'])}}}")
    lines.append(f"\\newcommand{{\\figFourIGHi}}{{{fmt_pairs(te, [m + 1.96 * s for m, s in zip(c4['ig_mean'], c4['ig_sd'])])}}}")
    lines.append(f"\\newcommand{{\\figFourIGLo}}{{{fmt_pairs(te, [m - 1.96 * s for m, s in zip(c4['ig_mean'], c4['ig_sd'])])}}}")
    lines.append(f"\\newcommand{{\\figFourPoisMean}}{{{fmt_pairs(te, c4['pois_mean'])}}}")
    lines.append(f"\\newcommand{{\\figFourPoisHi}}{{{fmt_pairs(te, [m + 1.96 * s for m, s in zip(c4['pois_mean'], c4['pois_sd'])])}}}")
    lines.append(f"\\newcommand{{\\figFourPoisLo}}{{{fmt_pairs(te, [m - 1.96 * s for m, s in zip(c4['pois_mean'], c4['pois_sd'])])}}}")
    lines.append(f"\\newcommand{{\\figFourDetMean}}{{{fmt_pairs(c4['det_pts'], c4['det_mean'])}}}")

    # Fig 5
    c5 = data["check5_stream"]
    p5 = c5["paths"]
    t5 = p5["t"]
    # Subsample every 2nd point (0.20 yr) for compact TeX compilation while preserving steps
    idx5 = list(range(0, len(t5), 2))
    if idx5[-1] != len(t5) - 1:
        idx5.append(len(t5) - 1)
    t5_sub = [t5[i] for i in idx5]
    lines.append(f"\\newcommand{{\\figFiveLim}}{{{fmt_pairs(t5_sub, [p5['donsker_limit'][i] for i in idx5])}}}")
    lines.append(f"\\newcommand{{\\figFiveThMed}}{{{fmt_pairs(t5_sub, [p5['th012'][i] for i in idx5])}}}")
    lines.append(f"\\newcommand{{\\figFiveThCoarse}}{{{fmt_pairs(t5_sub, [p5['th045'][i] for i in idx5])}}}")
    lines.append(f"\\newcommand{{\\figFiveBG}}{{{fmt_pairs(t5_sub, [p5['bilateral_gamma'][i] for i in idx5])}}}")
    m5 = c5["mortality"]
    lines.append(f"\\newcommand{{\\figFiveMortHist}}{{{fmt_pairs(m5['hist_x'], m5['hist_dens'])}}}")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "draft4_sim_data.json")
    with open(data_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    fig_dir = os.path.join(base_dir, "figures")
    os.makedirs(fig_dir, exist_ok=True)

    outputs = [
        plot_fig1_wald_logit(data, fig_dir),
        plot_fig2_subconscious_incubation(data, fig_dir),
        plot_fig3_coupled_and_anticipation(data, fig_dir),
        plot_fig4_util_and_bridges(data, fig_dir),
        plot_fig5_stream_of_consciousness(data, fig_dir),
    ]
    coords_path = os.path.join(base_dir, "draft4_plot_coords.tex")
    write_pgfplots_tex(data, coords_path)

    for png_p, svg_p in outputs:
        print(f"Generated {png_p} and {svg_p}")
    print(f"Exported PGFPlots coordinate macros to {coords_path}")


if __name__ == "__main__":
    main()
