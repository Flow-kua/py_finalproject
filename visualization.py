import numpy as np
from matplotlib.figure import Figure


def score_chart(scores):
    # 图库编号从 1 开始，最高分对应的柱子用深蓝色标出。
    best = np.argmax(scores)
    width = max(10, len(scores) * 0.76)
    fig = Figure(figsize=(width, 1.9), dpi=150)
    ax = fig.add_axes([0.055, 0.16, 0.935, 0.81])
    colors = ["#2857db" if i == best else "#b3c9fa" for i in range(len(scores))]
    ids = np.arange(1, len(scores) + 1)
    bars = ax.bar(ids, scores, width=0.52, color=colors)
    labels = ax.bar_label(bars, fmt="%.3f", padding=4, fontsize=9, color="#394865")
    labels[best].set_color("#214aca")
    labels[best].set_weight("bold")
    ax.set_xticks(ids, [f"{n:02}" for n in ids])
    ax.set_xlim(0.5, len(scores) + 0.5)
    ax.set_ylim(min(0, float(scores.min()) - 0.18), max(1, float(scores.max()) + 0.2))
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e7ebf4", linestyle="--")
    ax.tick_params(length=0, labelsize=9, colors="#62708a", pad=6)
    return fig
