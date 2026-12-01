"""Draw the homepage comparison from Peng et al., Neural Networks (2025), Table 1."""

from io import BytesIO
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties, findfont
from PIL import Image


OUTPUT = Path(__file__).resolve().parents[1] / "public" / "imagery"
# Mean SSIM across training settings. Each pair is (baseline CNN, WISA with CNN).
SCORES = ((0.5319, 0.7290), (0.2324, 0.5459))
PAPER = "#ffffff"
INK = "#1d2027"
BASELINE = "#454a55"
WISA = "#273ea5"
CONNECTOR = "#8493bf"
GRID = "#cad0db"


def render(language):
    chinese = language == "zh"
    font = findfont(FontProperties(family=["Microsoft YaHei", "Noto Sans CJK SC"] if chinese
                                  else ["Inter", "Arial", "DejaVu Sans"]), fallback_to_default=False)
    figure = Figure(figsize=(3.6, 1.38), dpi=360, facecolor=PAPER)
    FigureCanvasAgg(figure)
    # All elements share one coordinate system, scaled to a 360-pixel-wide column.
    plot = figure.add_axes([0, 0, 1, 1], xlim=(0, 360), ylim=(0, 138))
    plot.axis("off")
    plot.set_facecolor(PAPER)

    def text(x, y, label, size=9, color=INK, align="left"):
        plot.text(x, y, label, ha=align, va="center", color=color,
                  fontproperties=FontProperties(fname=font, size=size))

    def marker(x, y, enhanced):
        plot.plot(x, y, marker="D" if enhanced else "o", markersize=4.6, markeredgewidth=1.2,
                  markeredgecolor=WISA if enhanced else BASELINE,
                  markerfacecolor=WISA if enhanced else PAPER, linestyle="none", zorder=3)

    text(6, 125, "平均 SSIM" if chinese else "Mean SSIM", 10)
    marker(177, 125, False)
    text(187, 125, "CNN")
    marker(239, 125, True)
    text(249, 125, "WISA + CNN", color=WISA)

    left, right = 106, 346
    for tick in (0, .5, 1):
        x = left + tick * (right - left)
        plot.vlines(x, 23, 101, colors=GRID, linewidth=.55, linestyles="dotted")
        text(x, 10, f"{tick:g}", size=8.2, color=BASELINE, align="center")
    plot.hlines(23, left, right, colors=GRID, linewidth=.7)

    stimuli = ("蝾螈视频", "老虎视频") if chinese else ("Salamander clip", "Tiger clip")
    for name, values, y in zip(stimuli, SCORES, (80, 43)):
        text(6, y, name, 8.8)
        start, end = [left + value * (right - left) for value in values]
        plot.hlines(y, start, end, color=CONNECTOR, linewidth=2.0)
        marker(start, y, False)
        marker(end, y, True)
        text(start, y + 13, f"{values[0]:.3f}", 8.4, BASELINE, "center")
        text(end, y + 13, f"{values[1]:.3f}", 8.4, WISA, "center")

    with BytesIO() as buffer:
        figure.savefig(buffer, format="png", dpi=360, facecolor=PAPER)
        buffer.seek(0)
        with Image.open(buffer) as result:
            result.convert("RGB").save(OUTPUT / f"wisa-ssim-{language}.webp",
                                       format="WEBP", lossless=True, method=6)


if __name__ == "__main__":
    for lang in ("zh", "en"):
        render(lang)
