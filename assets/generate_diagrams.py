"""
Module 15 — Unified Data Architecture Diagram
Generates: assets/unified_data_architecture.png
Run from the assets/ directory or adjust the output path below.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

# ---------------------------------------------------------------------------
# Color palette
# ---------------------------------------------------------------------------
BG     = "#0D1117"
CARD   = "#161B22"
BORDER = "#30363D"
BLUE   = "#58A6FF"
GREEN  = "#3FB950"
ORANGE = "#F78166"
PURPLE = "#BC8CFF"
YELLOW = "#E3B341"
TEAL   = "#39D353"
WHITE  = "#E6EDF3"
MUTED  = "#8B949E"

fig, ax = plt.subplots(figsize=(16, 11))
fig.set_facecolor(BG)
ax.set_facecolor(BG)
ax.set_xlim(0, 16)
ax.set_ylim(0, 11)
ax.axis("off")

# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def draw_box(ax, x, y, w, h, label, color, fontsize=9, sublabel=None):
    box = FancyBboxPatch((x, y), w, h,
                         boxstyle="round,pad=0.08",
                         facecolor=CARD, edgecolor=color, linewidth=1.8)
    ax.add_patch(box)
    cy = y + h / 2 + (0.12 if sublabel else 0)
    ax.text(x + w / 2, cy, label, ha="center", va="center",
            color=color, fontsize=fontsize, fontweight="bold",
            fontfamily="monospace")
    if sublabel:
        ax.text(x + w / 2, y + h / 2 - 0.22, sublabel, ha="center", va="center",
                color=MUTED, fontsize=7, fontfamily="monospace")


def draw_dashed_rect(ax, x, y, w, h, color, label, label_y_offset=0):
    rect = mpatches.FancyBboxPatch((x, y), w, h,
                                   boxstyle="round,pad=0.1",
                                   facecolor="none", edgecolor=color,
                                   linewidth=1.2, linestyle="--")
    ax.add_patch(rect)
    ax.text(x + w / 2, y + h + label_y_offset + 0.08, label,
            ha="center", va="bottom", color=color,
            fontsize=8, fontstyle="italic")


def arrow(ax, x1, y1, x2, y2, color=MUTED):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color,
                                lw=1.4, mutation_scale=12))

# ---------------------------------------------------------------------------
# Title
# ---------------------------------------------------------------------------
ax.text(8, 10.55, "Module 15 — Unified Data Architecture",
        ha="center", va="center", color=WHITE,
        fontsize=14, fontweight="bold", fontfamily="monospace")

# ---------------------------------------------------------------------------
# Docker Compose outer wrapper (dashed)
# ---------------------------------------------------------------------------
draw_dashed_rect(ax, 0.3, 0.5, 12.8, 9.7, BORDER, "Docker Compose", label_y_offset=0.0)

# ---------------------------------------------------------------------------
# TOP ROW — Sources  (y ~ 8.2)
# ---------------------------------------------------------------------------
src_y = 7.9
draw_box(ax, 0.7,  src_y, 2.2, 0.9, "PostgreSQL", BLUE,   sublabel="Source DB")
draw_box(ax, 3.1,  src_y, 2.2, 0.9, "MongoDB",    ORANGE, sublabel="Document Store")
draw_box(ax, 5.5,  src_y, 2.2, 0.9, "External API", MUTED, sublabel="REST / JSON")
draw_box(ax, 7.9,  src_y, 2.2, 0.9, "CSV Files",   MUTED, sublabel="Flat Files")

# ---------------------------------------------------------------------------
# MIDDLE — Airflow DAG (center, large)
# ---------------------------------------------------------------------------
af_x, af_y, af_w, af_h = 2.8, 5.6, 5.5, 1.6
draw_box(ax, af_x, af_y, af_w, af_h, "Airflow DAG", GREEN, fontsize=12,
         sublabel="Orchestration Layer  |  @hourly schedule")

# ---------------------------------------------------------------------------
# BELOW AIRFLOW — Redis (left) and Spark (right)
# ---------------------------------------------------------------------------
draw_box(ax, 1.8, 3.5, 2.5, 1.1, "Redis Cache",    GREEN,  sublabel="TTL summaries")
draw_box(ax, 6.2, 3.5, 2.5, 1.1, "Apache Spark",   PURPLE, sublabel="Batch processing")

# ---------------------------------------------------------------------------
# BOTTOM ROW — Destinations  (y ~ 1.4)
# ---------------------------------------------------------------------------
dst_y = 1.4
draw_box(ax, 0.7,  dst_y, 2.5, 1.0, "BigQuery",         YELLOW, sublabel="Cloud Warehouse")
draw_box(ax, 3.5,  dst_y, 2.5, 1.0, "PostgreSQL Results", BLUE,  sublabel="Curated tables")
draw_box(ax, 6.3,  dst_y, 2.5, 1.0, "Data Warehouse",    YELLOW, sublabel="Snowflake / BQ")

# ---------------------------------------------------------------------------
# RIGHT SIDE — Monitoring
# ---------------------------------------------------------------------------
draw_box(ax, 10.4, 5.8, 2.4, 1.2, "Prometheus", TEAL,  sublabel="Metrics scrape")
draw_box(ax, 10.4, 4.2, 2.4, 1.2, "Grafana",    TEAL,  sublabel="Dashboards")
draw_dashed_rect(ax, 10.1, 3.9, 3.0, 3.5, TEAL, "Monitoring", label_y_offset=0.0)

# ---------------------------------------------------------------------------
# ARROWS — Sources → Airflow
# ---------------------------------------------------------------------------
for sx in [1.8, 4.2, 6.6, 9.0]:
    arrow(ax, sx, src_y, 5.55, af_y + af_h, MUTED)

# Airflow → Redis
arrow(ax, 3.8, af_y, 3.05, 3.5 + 1.1, GREEN)

# Airflow → Spark
arrow(ax, 7.5, af_y, 7.45, 3.5 + 1.1, PURPLE)

# Redis → BigQuery
arrow(ax, 3.05, 3.5, 1.95, dst_y + 1.0, GREEN)

# Spark → PostgreSQL Results + Data Warehouse
arrow(ax, 7.45, 3.5, 4.75, dst_y + 1.0, PURPLE)
arrow(ax, 7.75, 3.5, 7.55, dst_y + 1.0, YELLOW)

# Airflow → Monitoring
arrow(ax, 8.3, af_y + af_h / 2, 10.4, 6.4, TEAL)

# ---------------------------------------------------------------------------
# Legend
# ---------------------------------------------------------------------------
legend_items = [
    mpatches.Patch(color=BLUE,   label="Relational / SQL"),
    mpatches.Patch(color=ORANGE, label="Document / NoSQL"),
    mpatches.Patch(color=GREEN,  label="Orchestration / Cache"),
    mpatches.Patch(color=PURPLE, label="Distributed Compute"),
    mpatches.Patch(color=YELLOW, label="Cloud Warehouse"),
    mpatches.Patch(color=TEAL,   label="Monitoring"),
    mpatches.Patch(color=MUTED,  label="External Source"),
]
leg = ax.legend(handles=legend_items, loc="lower right",
                framealpha=0.15, facecolor=CARD,
                edgecolor=BORDER, labelcolor=WHITE,
                fontsize=7.5, ncol=2)

# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------
import os
out_dir = os.path.dirname(os.path.abspath(__file__))
out_path = os.path.join(out_dir, "unified_data_architecture.png")
fig.savefig(out_path, dpi=180, bbox_inches="tight",
            facecolor=BG, edgecolor="none")
print(f"Saved: {out_path}")
