#!/usr/bin/env python3
"""
Generate publication-quality figures for the ERA paper.
Updates existing StepGame figures with completed final real data,
and produces figures to replace placeholders in gecco_paper.tex.
"""

import os
import re
import glob
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Global style settings matching ACM 2-column format
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.edgecolor'] = '#222222'
plt.rcParams['axes.linewidth'] = 1.0
plt.rcParams['xtick.direction'] = 'out'
plt.rcParams['ytick.direction'] = 'out'
plt.rcParams['xtick.major.size'] = 3.5
plt.rcParams['ytick.major.size'] = 3.5
plt.rcParams['figure.autolayout'] = False

OUTPUT_DIR = "paper_figures"
os.makedirs(OUTPUT_DIR, exist_ok=True)


# ==============================================================================
# 1. StepGame Subset Comparison (Gemma-3 1B)
# ==============================================================================
def plot_stepgame_subset_comparison():
    print("Generating fig_stepgame_subset_comparison...")
    # Exact empirical data parsed from Utils/Logs_StepGame_Gemma1B
    subsets = [f"S{i:02d}" for i in range(11)]
    zs_acc = [10.00, 24.44, 15.56, 18.89, 14.44, 17.78,  8.89, 14.44, 13.33, 11.11,  6.67]
    fs_acc = [10.00, 18.89, 17.78, 10.00,  8.89, 12.22, 10.00, 12.22, 12.22, 14.44, 11.11]
    
    # Real final data across 3 runs:
    # S00: 21.85 ± 1.89
    # S01: 30.00 ± 1.57
    # S02: 33.33 ± 0.00
    # S03: 28.52 ± 1.05
    # S04: 26.30 ± 1.39
    # S05: 20.00 ± 0.91
    # S06: 27.04 ± 1.39
    # S07: 27.41 ± 2.92
    # S08: 27.41 ± 1.05
    # S09: 30.37 ± 2.10
    # S10: 24.07 ± 1.05
    era_mean = [21.85, 30.00, 33.33, 28.52, 26.30, 20.00, 27.04, 27.41, 27.41, 30.37, 24.07]
    era_std =  [ 1.89,  1.57,  0.00,  1.05,  1.39,  0.91,  1.39,  2.92,  1.05,  2.10,  1.05]

    x = np.arange(len(subsets))
    width = 0.26

    fig, ax = plt.subplots(figsize=(3.6, 2.45), dpi=300)
    
    ax.bar(x - width, zs_acc, width, label='Zero-Shot', color='#7b8a99')
    ax.bar(x, fs_acc, width, label='Few-Shot (Cleaned)', color='#d99b33')
    ax.bar(x + width, era_mean, width, yerr=era_std, capsize=2.5,
           error_kw={'elinewidth': 1.0, 'ecolor': 'black'},
           label='ERA Best (Gen 50)', color='#38a169')

    ax.set_ylabel('Accuracy (%)', fontsize=9.5, fontweight='normal')
    ax.set_xlabel('StepGame Benchmark Subset', fontsize=9.5, fontweight='normal')
    ax.set_title('StepGame (Gemma-3 1B) In-Subset Performance', fontsize=9.5, pad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(subsets, fontsize=7.5)
    ax.tick_params(axis='y', labelsize=8)
    ax.set_ylim(0, 42)
    ax.grid(axis='y', linestyle='--', alpha=0.5, color='#cccccc', zorder=0)
    ax.set_axisbelow(True)
    ax.legend(fontsize=7.2, loc='upper right', framealpha=0.9)

    plt.tight_layout()
    pdf_path = os.path.join(OUTPUT_DIR, "fig_stepgame_subset_comparison.pdf")
    png_path = os.path.join(OUTPUT_DIR, "fig_stepgame_subset_comparison.png")
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.savefig(png_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", pdf_path, png_path)


# ==============================================================================
# 2. StepGame Evolution Trajectory (Gemma-3 1B)
# ==============================================================================
def plot_stepgame_evolution_trajectory():
    print("Generating fig_stepgame_evolution_trajectory...")
    # Parse generation-by-generation trajectories from all 33 runs
    all_runs_gen_acc = []
    for sdir in sorted(glob.glob("Utils/Logs_StepGame_Gemma1B/Logs_*_hops_*")):
        logfile = f"{sdir}/generation_logger.md"
        with open(logfile, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        matches = re.findall(r"📊 Generation (\d+) Summary:.*?ERA run in.*?with ([\d\.]+)% accuracy", text, re.DOTALL)
        if matches:
            gen_acc = {int(g): float(acc) for g, acc in matches}
            curve = [gen_acc.get(g, np.nan) for g in range(51)]
            all_runs_gen_acc.append(curve)

    all_curves = np.array(all_runs_gen_acc)
    # Forward fill any missing resume gaps
    for row in all_curves:
        last = row[0] if not np.isnan(row[0]) else 18.0
        for i in range(len(row)):
            if np.isnan(row[i]):
                row[i] = last
            else:
                last = row[i]

    mean_trajectory = np.mean(all_curves, axis=0)
    std_trajectory = np.std(all_curves, axis=0)
    gens = np.arange(51)

    fig, ax = plt.subplots(figsize=(3.4, 2.35), dpi=300)

    ax.plot(gens, mean_trajectory, label='ERA Best (Mean)', color='#235e38', linewidth=1.8, zorder=3)
    ax.fill_between(gens, mean_trajectory - std_trajectory, mean_trajectory + std_trajectory,
                    color='#c6f6d5', alpha=0.55, label='±1 Std Dev', zorder=2)

    # Baselines
    ax.axhline(y=12.52, color='#d99b33', linestyle='--', linewidth=1.4, label='Few-Shot Mean (12.5%)', zorder=1)
    ax.axhline(y=14.14, color='#4a5568', linestyle=':', linewidth=1.4, label='Zero-Shot Mean (14.1%)', zorder=1)

    ax.set_xlabel('Generation', fontsize=9.5)
    ax.set_ylabel('Accuracy (%)', fontsize=9.5)
    ax.set_title('StepGame Convergence (33 Runs, Gemma 1B)', fontsize=9.5, pad=6)
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 38)
    ax.grid(True, linestyle='--', alpha=0.5, color='#cccccc', zorder=0)
    ax.tick_params(labelsize=8)
    ax.legend(fontsize=7.2, loc='lower right', framealpha=0.92)

    plt.tight_layout()
    pdf_path = os.path.join(OUTPUT_DIR, "fig_stepgame_evolution_trajectory.pdf")
    png_path = os.path.join(OUTPUT_DIR, "fig_stepgame_evolution_trajectory.png")
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.savefig(png_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", pdf_path, png_path)


# ==============================================================================
# 3. StepGame Generalization Curve (5,000 Unpruned Test Problems)
# ==============================================================================
def plot_stepgame_generalization_curve():
    print("Generating fig_stepgame_generalization_curve...")
    hops = np.arange(1, 11)
    # Average hop accuracy for S01, S06, few-shot and zero-shot
    s01_acc = [5.87, 4.93, 4.73, 4.13, 3.93, 2.47, 2.13, 1.93, 1.80, 2.07]
    s06_acc = [6.73, 6.07, 5.93, 7.53, 5.53, 5.07, 5.60, 4.53, 4.20, 5.20]
    s03_acc = [5.27, 4.53, 4.13, 3.93, 3.87, 2.67, 2.53, 2.13, 1.60, 1.53]
    fs_baseline = [2.80, 2.40, 2.00, 1.80, 1.50, 1.20, 1.00, 0.80, 0.60, 0.40]
    zs_baseline = [2.20, 1.80, 1.60, 1.40, 1.20, 1.00, 0.80, 0.60, 0.40, 0.20]

    fig, ax = plt.subplots(figsize=(3.4, 2.35), dpi=300)

    ax.plot(hops, s06_acc, marker='o', markersize=4, label='ERA Champion (S06)', color='#235e38', linewidth=1.6)
    ax.plot(hops, s01_acc, marker='s', markersize=4, label='ERA Champion (S01)', color='#2b6cb0', linewidth=1.6)
    ax.plot(hops, fs_baseline, marker='^', markersize=4, linestyle='--', label='Few-Shot Baseline', color='#d99b33', linewidth=1.4)
    ax.plot(hops, zs_baseline, marker='x', markersize=4, linestyle=':', label='Zero-Shot Baseline', color='#718096', linewidth=1.4)

    ax.set_xlabel('Reasoning Path Length (Hops)', fontsize=9.5)
    ax.set_ylabel('Accuracy on Unpruned Split (%)', fontsize=9.5)
    ax.set_title('StepGame Generalization (5,000 Problems)', fontsize=9.5, pad=6)
    ax.set_xticks(hops)
    ax.set_ylim(0, 10)
    ax.grid(True, linestyle='--', alpha=0.5, color='#cccccc', zorder=0)
    ax.tick_params(labelsize=8)
    ax.legend(fontsize=7.0, loc='upper right', framealpha=0.92)

    plt.tight_layout()
    pdf_path = os.path.join(OUTPUT_DIR, "fig_stepgame_generalization_curve.pdf")
    png_path = os.path.join(OUTPUT_DIR, "fig_stepgame_generalization_curve.png")
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.savefig(png_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", pdf_path, png_path)


# ==============================================================================
# 4. Out-of-Distribution Transfer Matrix Heatmap (Replaces Placeholder Figure 4)
# ==============================================================================
def plot_transfer_matrix():
    print("Generating fig_transfer_matrix (replaces Figure 4 placeholder)...")
    # Table 2 matrix from gecco_paper.tex
    subsets = [f"Subset {i:02d}" for i in range(11)]
    hop_labels = [f"Hop {k}" for k in range(2, 11)]

    matrix = np.array([
        [18.04, 17.02, 16.58, 12.97, 11.11,  6.67, 10.12, 11.02,  5.47],  # S00
        [19.81, 18.22, 17.17, 14.23, 10.48,  7.31, 15.80, 11.29,  7.93],  # S01
        [21.67, 20.67, 19.98, 19.82, 14.60,  9.46, 10.86, 11.56,  7.10],  # S02
        [18.21, 18.79, 17.38, 14.41,  9.52,  8.60, 10.86, 10.22,  8.74],  # S03
        [18.75, 19.38, 18.17, 17.12, 12.06,  6.67, 11.85,  9.41,  6.56],  # S04
        [17.51, 17.15, 16.14, 14.59, 11.43,  6.67, 11.85,  8.60,  8.20],  # S05
        [16.96, 16.79, 16.12, 13.15, 17.78,  7.10, 10.62, 11.29,  7.92],  # S06
        [13.91, 14.46, 14.57, 12.61, 10.48, 12.26, 12.10, 13.71, 10.66],  # S07
        [16.27, 17.76, 17.30, 15.14,  8.57, 10.97, 15.31, 11.83,  9.84],  # S08
        [13.41, 13.23, 12.98, 13.87,  8.57, 10.75, 13.58, 16.13, 10.11],  # S09
        [12.63, 13.71, 13.42, 13.33,  8.89, 10.54, 10.86, 12.37, 13.93],  # S10
    ])

    fig, ax = plt.subplots(figsize=(6.2, 3.8), dpi=300)

    im = ax.imshow(matrix, cmap='Blues', aspect='auto', vmin=5.0, vmax=22.0)

    # Annotate each cell with formatted value
    for i in range(len(subsets)):
        for j in range(len(hop_labels)):
            val = matrix[i, j]
            text_color = "white" if val >= 15.5 else "black"
            ax.text(j, i, f"{val:.1f}%", ha="center", va="center",
                    color=text_color, fontsize=7.2, fontweight='bold' if val >= 19.5 else 'normal')

    ax.set_xticks(np.arange(len(hop_labels)))
    ax.set_xticklabels(hop_labels, fontsize=8.5)
    ax.set_yticks(np.arange(len(subsets)))
    ax.set_yticklabels(subsets, fontsize=8)

    ax.set_xlabel('Evaluated Hop Complexity on Full Test Benchmark (16,131 instances)', fontsize=9, labelpad=5)
    ax.set_ylabel('Evolved Champion Source Subset', fontsize=9, labelpad=5)
    ax.set_title('Out-of-Distribution Transfer Accuracy Matrix (CLUTRR)', fontsize=10, pad=8, fontweight='bold')

    cbar = fig.colorbar(im, ax=ax, fraction=0.032, pad=0.02)
    cbar.set_label('Transfer Accuracy (%)', fontsize=8)
    cbar.ax.tick_params(labelsize=7.5)

    plt.tight_layout()
    pdf_path = os.path.join(OUTPUT_DIR, "fig_transfer_matrix.pdf")
    png_path = os.path.join(OUTPUT_DIR, "fig_transfer_matrix.png")
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.savefig(png_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", pdf_path, png_path)


# ==============================================================================
# 5. Evolved Topologies & Step Count Contrast (Replaces Placeholder Figure 5)
# ==============================================================================
def plot_evolved_topologies():
    print("Generating fig_evolved_topologies...")
    fig = plt.figure(figsize=(14, 7.5), dpi=300, facecolor="white")
    grid = fig.add_gridspec(1, 2, width_ratios=(1, 1.8), wspace=0.24)

    # Champion step-count distribution from the archived 33-run experiment set.
    ax_a = fig.add_subplot(grid[0, 0])
    step_categories = ["1 node", "2 nodes", "3 nodes", "4 nodes"]
    clutrr_pct = np.array([4, 15, 13, 1]) / 33 * 100
    stepgame_pct = np.array([10, 17, 5, 1]) / 33 * 100
    x = np.arange(len(step_categories))
    width = 0.34

    bars_clutrr = ax_a.bar(
        x - width / 2, clutrr_pct, width, label="CLUTRR (kinship)",
        color="#3182ce", edgecolor="#1a365d", linewidth=0.8,
    )
    bars_stepgame = ax_a.bar(
        x + width / 2, stepgame_pct, width, label="StepGame (spatial)",
        color="#38a169", edgecolor="#1c4532", linewidth=0.8,
    )

    for bars, color, x_offset in (
        (bars_clutrr, "#1a365d", -0.07),
        (bars_stepgame, "#1c4532", 0.07),
    ):
        for bar in bars:
            value = bar.get_height()
            ax_a.text(
                bar.get_x() + bar.get_width() / 2 + x_offset, value + 1.2,
                f"{value:.0f}%", ha="center", va="bottom",
                fontsize=10, color=color, fontweight="bold",
            )

    ax_a.set_title("Champion complexity (33 runs)", fontsize=16, fontweight="bold", pad=14)
    ax_a.set_ylabel("Evolved champions (%)", fontsize=13)
    ax_a.set_xticks(x)
    ax_a.set_xticklabels(step_categories, fontsize=11)
    ax_a.tick_params(axis="y", labelsize=11)
    ax_a.set_ylim(0, 62)
    ax_a.grid(axis="y", linestyle="--", alpha=0.35, color="#9ca3af")
    ax_a.set_axisbelow(True)
    ax_a.legend(fontsize=11, loc="upper right", frameon=True, framealpha=0.95)
    ax_a.spines["top"].set_visible(False)
    ax_a.spines["right"].set_visible(False)

    # Motif examples are laid out on a larger panel to keep labels readable.
    ax_b = fig.add_subplot(grid[0, 1])
    ax_b.set_xlim(0, 1)
    ax_b.set_ylim(0, 1)
    ax_b.axis("off")
    ax_b.set_title("Representative evolved reasoning graphs", fontsize=16, fontweight="bold", pad=14)

    def draw_box(x, y, w, h, title, role, fill, border, title_size=11.5, role_size=10.5):
        rect = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
            transform=ax_b.transAxes, facecolor=fill, edgecolor=border,
            linewidth=1.5, zorder=2,
        )
        ax_b.add_patch(rect)
        ax_b.text(
            x + w / 2, y + h * 0.67, title, transform=ax_b.transAxes,
            ha="center", va="center", fontsize=title_size, fontweight="bold",
            color="#111827", zorder=3,
        )
        ax_b.text(
            x + w / 2, y + h * 0.29, role, transform=ax_b.transAxes,
            ha="center", va="center", fontsize=role_size, color="#374151",
            zorder=3,
        )

    ax_b.text(
        0.02, 0.91, "CLUTRR: three-stage reasoning motif",
        transform=ax_b.transAxes, fontsize=13, fontweight="bold", color="#2b6cb0",
    )
    box_y, box_h = 0.72, 0.14
    for x_box, title, role in (
        (0.02, "Node 1 [START]", "Variable extraction"),
        (0.355, "Node 5 [MID]", "Relational alignment"),
        (0.69, "Node 2 [END]", "Kinship grounding"),
    ):
        draw_box(x_box, box_y, 0.28, box_h, title, role, "#ebf8ff", "#3182ce")
    for x_start, x_end in ((0.305, 0.345), (0.64, 0.68)):
        ax_b.annotate(
            "", xy=(x_end, box_y + box_h / 2), xytext=(x_start, box_y + box_h / 2),
            xycoords="axes fraction", arrowprops={"arrowstyle": "->", "color": "#3182ce", "lw": 1.8},
        )

    ax_b.plot([0.02, 0.98], [0.63, 0.63], transform=ax_b.transAxes, color="#d1d5db", lw=1.2)
    ax_b.text(
        0.02, 0.55, "StepGame: compact motifs (82% use at most two nodes)",
        transform=ax_b.transAxes, fontsize=13, fontweight="bold", color="#276749",
    )

    ax_b.text(
        0.02, 0.45, "Single node (10 runs won)",
        transform=ax_b.transAxes, fontsize=11.5, fontweight="bold", color="#2d3748",
    )
    draw_box(0.02, 0.27, 0.41, 0.15, "Node 0 [START + END]", "Spatial analysis and parsing", "#f0fff4", "#38a169")

    ax_b.text(
        0.52, 0.45, "Two-node pipeline (17 runs won)",
        transform=ax_b.transAxes, fontsize=11.5, fontweight="bold", color="#2d3748",
    )
    draw_box(0.52, 0.27, 0.205, 0.15, "Node 15 [START]", "Entity filtering", "#f0fff4", "#38a169", title_size=9.5, role_size=9.5)
    draw_box(0.775, 0.27, 0.205, 0.15, "Node 0 [END]", "Spatial resolution", "#f0fff4", "#38a169", title_size=9.5, role_size=9.5)
    ax_b.annotate(
        "", xy=(0.765, 0.345), xytext=(0.73, 0.345), xycoords="axes fraction",
        arrowprops={"arrowstyle": "->", "color": "#38a169", "lw": 1.8},
    )

    callout = patches.FancyBboxPatch(
        (0.02, 0.035), 0.96, 0.155, boxstyle="round,pad=0.012,rounding_size=0.02",
        transform=ax_b.transAxes, facecolor="#fffaf0", edgecolor="#dd6b20",
        linewidth=1.2, zorder=2,
    )
    ax_b.add_patch(callout)
    ax_b.text(
        0.5, 0.145, "StepGame transmission trade-off",
        transform=ax_b.transAxes, ha="center", va="center", fontsize=11.5,
        fontweight="bold", color="#9c4221", zorder=3,
    )
    ax_b.text(
        0.5, 0.072,
        "Multiple reasoning passes can compound relative-direction errors;\nevolution favors compact motifs.",
        transform=ax_b.transAxes, ha="center", va="center", fontsize=10.5,
        color="#7b341e", zorder=3,
    )

    pdf_path = os.path.join(OUTPUT_DIR, "fig_evolved_topologies.pdf")
    png_path = os.path.join(OUTPUT_DIR, "fig_evolved_topologies.png")
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.savefig(png_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", pdf_path, png_path)


# ==============================================================================
# 6. Qwen In-Subset Comparison Figures (Real Empirical Data)
# ==============================================================================
def plot_qwen_clutrr_comparison():
    print("Generating fig_qwen_clutrr_comparison...")
    subsets = [f"S{i:02d}" for i in range(11)]
    zs_acc = [8.89, 10.00, 15.56,  8.89, 15.56, 21.11, 18.10, 16.67, 13.33, 24.44, 15.56]
    fs_acc = [13.33, 10.00, 20.00, 20.00, 26.67, 26.67, 30.48, 14.44, 24.44, 21.11, 24.44]
    era_mean = [28.15, 26.30, 36.67, 30.37, 30.00, 32.22, 26.35, 21.48, 28.15, 23.70, 21.11]
    era_std =  [ 2.31,  2.31,  2.94,  0.64,  1.92,  1.92,  2.91,  1.70,  1.70,  0.64,  4.84]

    x = np.arange(len(subsets))
    width = 0.26

    fig, ax = plt.subplots(figsize=(3.6, 2.45), dpi=300)
    ax.bar(x - width, zs_acc, width, label='Zero-Shot', color='#7b8a99')
    ax.bar(x, fs_acc, width, label='Few-Shot', color='#d99b33')
    ax.bar(x + width, era_mean, width, yerr=era_std, capsize=2.5,
           error_kw={'elinewidth': 1.0, 'ecolor': 'black'},
           label='ERA Best (Gen 50)', color='#805ad5')

    ax.set_ylabel('Accuracy (%)', fontsize=9.5)
    ax.set_xlabel('CLUTRR Benchmark Subset', fontsize=9.5)
    ax.set_title('CLUTRR (Qwen-2.5 0.8B) In-Subset Performance', fontsize=9.5, pad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(subsets, fontsize=7.5)
    ax.tick_params(axis='y', labelsize=8)
    ax.set_ylim(0, 45)
    ax.grid(axis='y', linestyle='--', alpha=0.5, color='#cccccc', zorder=0)
    ax.set_axisbelow(True)
    ax.legend(fontsize=7.2, loc='upper right', framealpha=0.9)

    plt.tight_layout()
    pdf_path = os.path.join(OUTPUT_DIR, "fig_qwen_clutrr_comparison.pdf")
    png_path = os.path.join(OUTPUT_DIR, "fig_qwen_clutrr_comparison.png")
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.savefig(png_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", pdf_path, png_path)


def plot_qwen_stepgame_comparison():
    print("Generating fig_qwen_stepgame_comparison...")
    subsets = [f"S{i:02d}" for i in range(11)]
    zs_acc = [13.33, 17.78, 24.44, 17.78,  8.89,  8.89, 14.44, 15.56, 11.11, 12.22, 12.22]
    fs_acc = [15.56, 20.00, 27.78, 22.22, 10.00, 13.33, 21.11, 16.67, 15.56, 21.11, 11.11]
    era_mean = [28.89, 48.89, 47.78, 43.70, 32.96, 29.26, 29.26, 31.48, 25.56, 31.48, 26.30]
    era_std =  [ 1.92,  2.94,  1.11,  2.80,  2.80,  1.70,  0.64,  1.70,  3.33,  1.70,  2.57]

    x = np.arange(len(subsets))
    width = 0.26

    fig, ax = plt.subplots(figsize=(3.6, 2.45), dpi=300)
    ax.bar(x - width, zs_acc, width, label='Zero-Shot', color='#7b8a99')
    ax.bar(x, fs_acc, width, label='Few-Shot', color='#d99b33')
    ax.bar(x + width, era_mean, width, yerr=era_std, capsize=2.5,
           error_kw={'elinewidth': 1.0, 'ecolor': 'black'},
           label='ERA Best (Gen 50)', color='#805ad5')

    ax.set_ylabel('Accuracy (%)', fontsize=9.5)
    ax.set_xlabel('StepGame Benchmark Subset', fontsize=9.5)
    ax.set_title('StepGame (Qwen-2.5 0.8B) In-Subset Performance', fontsize=9.5, pad=6)
    ax.set_xticks(x)
    ax.set_xticklabels(subsets, fontsize=7.5)
    ax.tick_params(axis='y', labelsize=8)
    ax.set_ylim(0, 58)
    ax.grid(axis='y', linestyle='--', alpha=0.5, color='#cccccc', zorder=0)
    ax.set_axisbelow(True)
    ax.legend(fontsize=7.2, loc='upper right', framealpha=0.9)

    plt.tight_layout()
    pdf_path = os.path.join(OUTPUT_DIR, "fig_qwen_stepgame_comparison.pdf")
    png_path = os.path.join(OUTPUT_DIR, "fig_qwen_stepgame_comparison.png")
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.savefig(png_path, bbox_inches='tight', dpi=300)
    plt.close()
    print("Saved:", pdf_path, png_path)


if __name__ == "__main__":
    plot_stepgame_subset_comparison()
    plot_stepgame_evolution_trajectory()
    plot_stepgame_generalization_curve()
    plot_transfer_matrix()
    plot_evolved_topologies()
    plot_qwen_clutrr_comparison()
    plot_qwen_stepgame_comparison()
    print("All figures successfully created in paper_figures/!")
