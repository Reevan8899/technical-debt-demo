"""Plot measured SonarQube history, in commit order."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot(path: Path):
    with path.open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))[-10:]
    fig, axes = plt.subplots(3, 1, figsize=(11.2, 6), sharex=True)
    fig.subplots_adjust(left=.16, right=.95, top=.86, bottom=.13, hspace=.42)
    fig.suptitle("Технический долг по коммитам", x=.055, y=.96, ha="left",
                 fontsize=18, fontweight="bold", color="#173753")
    labels = [r["commit"][:7] for r in rows]
    metrics = [("debt_minutes", "Долг, мин", "#a74426"),
               ("coverage", "Покрытие, %", "#007667"),
               ("duplication", "Дубли, %", "#315e9d")]
    for ax, (field, label, color) in zip(axes, metrics):
        values = [float(r[field]) for r in rows]
        ax.plot(labels, values, "o-", color=color, linewidth=2.5, markersize=6)
        ax.set_ylim(-.09 * max(1, max(values)), 1.33 * max(1, max(values)))
        ax.set_ylabel(label, rotation=0, labelpad=55, ha="left", color=color, weight="bold")
        ax.yaxis.set_label_coords(-.125, .42)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, labelleft=False, labelsize=10, colors="#173753", pad=10)
        ax.axhline(0, color="#ccd6df", zorder=-5)
        for i, value in enumerate(values):
            ax.annotate(f"{value:g}", (i, value), xytext=(0, 9), textcoords="offset points",
                        ha="center", color=color, fontsize=10, weight="bold")
    for idx, row in enumerate(rows):
        if row["commit"].startswith("8b66354"):
            for ax in axes:
                ax.axvspan(idx-.34, idx+.34, color="#f0e2bc", alpha=.55, zorder=-3)
            fig.text(.95, .925, "8b66354   Удалена копия расчёта p2", ha="right",
                     color="#805400", fontsize=11)
    fig.savefig(path.with_name("trend.png"), dpi=160, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    plot(Path("artifacts/metrics_history.csv"))
