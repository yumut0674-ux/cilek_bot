from __future__ import annotations

from collections import Counter
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def create_watering_chart(history: list[datetime], output_dir: Path) -> Path | None:
    if not history:
        return None

    daily_counts = Counter(dt.date() for dt in history)
    sorted_dates = sorted(daily_counts.keys())

    labels = [d.strftime("%d.%m") for d in sorted_dates]
    values = [daily_counts[d] for d in sorted_dates]

    output_dir.mkdir(parents=True, exist_ok=True)

    with NamedTemporaryFile(suffix=".png", dir=output_dir, delete=False) as tmp_file:
        chart_path = Path(tmp_file.name)

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(labels, values, marker="o", linewidth=2)
    ax.set_title("Gunluk Sulama Olaylari")
    ax.set_xlabel("Tarih")
    ax.set_ylabel("Adet")
    ax.grid(alpha=0.3)

    if len(labels) > 8:
        for tick in ax.get_xticklabels():
            tick.set_rotation(45)
            tick.set_ha("right")

    fig.tight_layout()
    fig.savefig(chart_path, dpi=150)
    plt.close(fig)

    return chart_path
