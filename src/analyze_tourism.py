"""Analyze Guatemala tourism data and generate tables/figures.

Run from the project root:
    python src/analyze_tourism.py
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
FIG_DIR = PROJECT_ROOT / "outputs" / "figures"
TABLE_DIR = PROJECT_ROOT / "outputs" / "tables"

PAPER = "#F7F0E6"
INK = "#10251F"
MUTED = "#6C6A61"
GREEN = "#1E6B52"
JADE = "#2BA77B"
GOLD = "#C98A1B"
CORAL = "#D86B4A"
BLUE = "#276C9B"
GRID = "#D8D0C2"


def fmt_int(value: float | int) -> str:
    return f"{int(round(value)):,}"


def fmt_m(value: float | int) -> str:
    return f"{value / 1_000_000:.2f}M"


def fmt_pct(value: float | int) -> str:
    return f"{value * 100:.0f}%"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_label(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str, size: int, color: str = INK, bold: bool = False) -> None:
    draw.text(xy, text, font=load_font(size, bold), fill=color)


def save_line_chart(monthly: pd.DataFrame, out: Path) -> None:
    width, height = 1400, 820
    margin_l, margin_r, margin_t, margin_b = 120, 70, 120, 120
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw_label(draw, (margin_l, 40), "Monthly non-resident visitors", 38, INK, True)
    draw_label(draw, (margin_l, 84), "INGUAT monthly arrivals, 2024 vs. 2025", 22, MUTED)

    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b
    max_v = math.ceil(monthly["total_nonresident_visitors"].max() / 50_000) * 50_000
    min_v = 0

    for tick in range(0, max_v + 1, 50_000):
        y = margin_t + plot_h - (tick - min_v) / (max_v - min_v) * plot_h
        draw.line((margin_l, y, width - margin_r, y), fill=GRID, width=1)
        draw_label(draw, (28, int(y - 10)), f"{tick // 1000}k", 18, MUTED)

    colors = {2024: GOLD, 2025: GREEN}
    months = monthly[monthly["year"] == 2025].sort_values("month_number")["month"].tolist()
    x_positions = np.linspace(margin_l, width - margin_r, len(months))

    for year, group in monthly.groupby("year"):
        group = group.sort_values("month_number")
        points = []
        for x, value in zip(x_positions, group["total_nonresident_visitors"]):
            y = margin_t + plot_h - (value - min_v) / (max_v - min_v) * plot_h
            points.append((int(x), int(y)))
        draw.line(points, fill=colors[int(year)], width=5, joint="curve")
        for x, y in points:
            draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=colors[int(year)])
        draw_label(draw, (points[-1][0] - 70, points[-1][1] - 42), str(year), 24, colors[int(year)], True)

    for x, month in zip(x_positions, months):
        draw_label(draw, (int(x - 28), height - margin_b + 30), month[:3], 18, MUTED)

    img.save(out)


def save_origin_bar(origin: pd.DataFrame, out: Path) -> None:
    width, height = 1400, 820
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw_label(draw, (90, 40), "Visitor origin markets in 2025", 38, INK, True)
    draw_label(draw, (90, 84), "Top markets and regional groups; INGUAT annual 2025", 22, MUTED)

    exclude = {"TOTAL", "North America", "Central America"}
    top = (
        origin[(origin["year"] == 2025) & (~origin["origin"].isin(exclude))]
        .sort_values("total_visitors", ascending=False)
        .head(9)
    )
    max_v = top["total_visitors"].max()
    x0, y0 = 360, 145
    bar_w, bar_h, gap = 800, 42, 28

    for idx, row in enumerate(top.itertuples(index=False)):
        y = y0 + idx * (bar_h + gap)
        length = int(bar_w * row.total_visitors / max_v)
        color = GREEN if row.origin == "El Salvador" else JADE if row.origin == "United States" else GOLD if row.origin == "Honduras" else BLUE
        draw_label(draw, (80, y + 8), row.origin, 22, INK, True if idx < 3 else False)
        draw.rounded_rectangle((x0, y, x0 + length, y + bar_h), radius=9, fill=color)
        draw_label(draw, (x0 + length + 18, y + 7), f"{fmt_m(row.total_visitors)} ({fmt_pct(row.share_of_total)})", 22, INK, True)

    img.save(out)


def save_mix_chart(origin: pd.DataFrame, out: Path) -> None:
    width, height = 1400, 820
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw_label(draw, (90, 40), "Visitor type mix remained tourist-led", 38, INK, True)
    draw_label(draw, (90, 84), "Tourists stay overnight; excursionists are same-day visitors or cruise arrivals", 22, MUTED)

    totals = origin[origin["origin"] == "TOTAL"].sort_values("year")
    x0, y0 = 190, 220
    bar_w, bar_h, gap = 950, 90, 120
    for idx, row in enumerate(totals.itertuples(index=False)):
        y = y0 + idx * (bar_h + gap)
        total = row.tourists + row.excursionists
        tourist_w = int(bar_w * row.tourists / total)
        draw_label(draw, (90, y + 22), str(row.year), 34, INK, True)
        draw.rounded_rectangle((x0, y, x0 + bar_w, y + bar_h), radius=18, fill="#E3D8C8")
        draw.rounded_rectangle((x0, y, x0 + tourist_w, y + bar_h), radius=18, fill=GREEN)
        draw.rectangle((x0 + tourist_w - 18, y, x0 + tourist_w, y + bar_h), fill=GREEN)
        draw.rounded_rectangle((x0 + tourist_w, y, x0 + bar_w, y + bar_h), radius=18, fill=GOLD)
        draw_label(draw, (x0 + 28, y + 27), f"Tourists {fmt_pct(row.tourists / total)}", 26, "white", True)
        draw_label(draw, (x0 + tourist_w + 28, y + 27), f"Excursionists {fmt_pct(row.excursionists / total)}", 26, INK, True)
        draw_label(draw, (x0 + bar_w + 25, y + 27), fmt_m(total), 28, INK, True)

    img.save(out)


def save_historical_chart(wb: pd.DataFrame, out: Path) -> None:
    width, height = 1400, 820
    margin_l, margin_r, margin_t, margin_b = 120, 170, 120, 120
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw_label(draw, (margin_l, 40), "Regional context from the World Bank", 38, INK, True)
    draw_label(draw, (margin_l, 84), "International tourism arrivals, 2010-2020; comparable Central America series", 22, MUTED)

    arrivals = wb[
        (wb["indicator_code"] == "ST.INT.ARVL")
        & (wb["value"].notna())
        & (wb["year"].between(2010, 2020))
        & (wb["country"].isin(["Guatemala", "Costa Rica", "Panama", "El Salvador", "Honduras"]))
    ].copy()

    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b
    max_v = math.ceil(arrivals["value"].max() / 500_000) * 500_000
    for tick in range(0, int(max_v) + 1, 500_000):
        y = margin_t + plot_h - tick / max_v * plot_h
        draw.line((margin_l, y, width - margin_r, y), fill=GRID, width=1)
        draw_label(draw, (28, int(y - 10)), f"{tick / 1_000_000:.1f}M", 18, MUTED)

    years = list(range(2010, 2021))
    x_positions = np.linspace(margin_l, width - margin_r, len(years))
    colors = {
        "Costa Rica": BLUE,
        "Guatemala": GREEN,
        "Panama": GOLD,
        "El Salvador": CORAL,
        "Honduras": "#6A4C93",
    }
    for country, group in arrivals.groupby("country"):
        group = group.set_index("year").reindex(years)
        points = []
        for x, value in zip(x_positions, group["value"]):
            if pd.isna(value):
                continue
            y = margin_t + plot_h - value / max_v * plot_h
            points.append((int(x), int(y)))
        if len(points) > 1:
            draw.line(points, fill=colors[country], width=4)
            draw_label(draw, (points[-1][0] + 12, points[-1][1] - 12), country, 18, colors[country], True)

    for i, year in enumerate(years):
        if year % 2 == 0 or year == 2019:
            draw_label(draw, (int(x_positions[i] - 18), height - margin_b + 30), str(year), 17, MUTED)

    img.save(out)


def try_matplotlib_charts(monthly: pd.DataFrame, origin: pd.DataFrame, wb: pd.DataFrame) -> bool:
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns
    except Exception:
        return False

    sns.set_theme(style="whitegrid")
    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID})

    fig, ax = plt.subplots(figsize=(12, 6), facecolor=PAPER)
    ax.set_facecolor(PAPER)
    for year, group in monthly.groupby("year"):
        group = group.sort_values("month_number")
        ax.plot(group["month"].str[:3], group["total_nonresident_visitors"], marker="o", linewidth=3, label=str(year))
    ax.set_title("Monthly non-resident visitors", loc="left", fontsize=20, fontweight="bold")
    ax.set_ylabel("Visitors")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "monthly_visitors_2024_2025.png", dpi=160, facecolor=PAPER)
    plt.close(fig)

    exclude = {"TOTAL", "North America", "Central America"}
    top = origin[(origin["year"] == 2025) & (~origin["origin"].isin(exclude))].sort_values("total_visitors", ascending=False).head(9)
    fig, ax = plt.subplots(figsize=(12, 6), facecolor=PAPER)
    ax.set_facecolor(PAPER)
    sns.barplot(data=top, y="origin", x="total_visitors", ax=ax, color=GREEN)
    ax.set_title("Visitor origin markets in 2025", loc="left", fontsize=20, fontweight="bold")
    ax.set_xlabel("Visitors")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "origin_share_2025.png", dpi=160, facecolor=PAPER)
    plt.close(fig)

    totals = origin[origin["origin"] == "TOTAL"].sort_values("year")
    fig, ax = plt.subplots(figsize=(12, 5), facecolor=PAPER)
    ax.set_facecolor(PAPER)
    ax.barh(totals["year"].astype(str), totals["tourists"], color=GREEN, label="Tourists")
    ax.barh(totals["year"].astype(str), totals["excursionists"], left=totals["tourists"], color=GOLD, label="Excursionists")
    ax.set_title("Visitor type mix remained tourist-led", loc="left", fontsize=20, fontweight="bold")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "visitor_type_mix.png", dpi=160, facecolor=PAPER)
    plt.close(fig)

    arrivals = wb[
        (wb["indicator_code"] == "ST.INT.ARVL")
        & (wb["value"].notna())
        & (wb["year"].between(2010, 2020))
        & (wb["country"].isin(["Guatemala", "Costa Rica", "Panama", "El Salvador", "Honduras"]))
    ]
    fig, ax = plt.subplots(figsize=(12, 6), facecolor=PAPER)
    ax.set_facecolor(PAPER)
    for country, group in arrivals.groupby("country"):
        group = group.sort_values("year")
        ax.plot(group["year"], group["value"], marker="o", linewidth=2.5, label=country)
    ax.set_title("Regional context from the World Bank", loc="left", fontsize=20, fontweight="bold")
    ax.set_ylabel("International arrivals")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "world_bank_arrivals_2010_2020.png", dpi=160, facecolor=PAPER)
    plt.close(fig)
    return True


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)

    monthly = pd.read_csv(RAW_DIR / "inguat_monthly_visitors_2024_2025.csv")
    origin = pd.read_csv(RAW_DIR / "inguat_origin_visitors_2024_2025.csv")
    wb_path = RAW_DIR / "world_bank_tourism_indicators.csv"
    if not wb_path.exists():
        raise FileNotFoundError("Run src/fetch_worldbank_data.py before analysis.")
    wb = pd.read_csv(wb_path)

    monthly.to_csv(PROCESSED_DIR / "monthly_visitors_clean.csv", index=False)
    origin.to_csv(PROCESSED_DIR / "origin_visitors_clean.csv", index=False)
    wb_clean = wb[wb["value"].notna()].copy()
    wb_clean.to_csv(PROCESSED_DIR / "world_bank_tourism_clean.csv", index=False)

    m_2024 = monthly[monthly["year"] == 2024][["month_number", "month", "total_nonresident_visitors"]]
    m_2025 = monthly[monthly["year"] == 2025][["month_number", "total_nonresident_visitors"]]
    growth = m_2024.merge(m_2025, on="month_number", suffixes=("_2024", "_2025"))
    growth["absolute_change"] = growth["total_nonresident_visitors_2025"] - growth["total_nonresident_visitors_2024"]
    growth["relative_change"] = growth["absolute_change"] / growth["total_nonresident_visitors_2024"]
    growth.to_csv(TABLE_DIR / "monthly_growth_2025_vs_2024.csv", index=False)

    exclude = {"TOTAL", "North America", "Central America"}
    origin_rank = (
        origin[(origin["year"] == 2025) & (~origin["origin"].isin(exclude))]
        .sort_values("total_visitors", ascending=False)
        .reset_index(drop=True)
    )
    origin_rank.to_csv(TABLE_DIR / "origin_rank_2025.csv", index=False)

    arrivals_2019 = (
        wb_clean[(wb_clean["indicator_code"] == "ST.INT.ARVL") & (wb_clean["year"] == 2019)]
        .sort_values("value", ascending=False)
        .reset_index(drop=True)
    )
    arrivals_2019.to_csv(TABLE_DIR / "world_bank_arrivals_rank_2019.csv", index=False)

    total_2024 = int(origin[(origin["origin"] == "TOTAL") & (origin["year"] == 2024)]["total_visitors"].iloc[0])
    total_2025 = int(origin[(origin["origin"] == "TOTAL") & (origin["year"] == 2025)]["total_visitors"].iloc[0])
    tourists_2025 = int(origin[(origin["origin"] == "TOTAL") & (origin["year"] == 2025)]["tourists"].iloc[0])
    excursionists_2025 = int(origin[(origin["origin"] == "TOTAL") & (origin["year"] == 2025)]["excursionists"].iloc[0])
    peak_month = monthly[monthly["year"] == 2025].sort_values("total_nonresident_visitors", ascending=False).iloc[0]
    lowest_month = monthly[monthly["year"] == 2025].sort_values("total_nonresident_visitors").iloc[0]
    key_metrics = pd.DataFrame(
        [
            {"metric": "2025 non-resident visitors", "value": total_2025, "formatted": fmt_m(total_2025)},
            {"metric": "Growth vs 2024", "value": (total_2025 - total_2024) / total_2024, "formatted": fmt_pct((total_2025 - total_2024) / total_2024)},
            {"metric": "2025 tourists", "value": tourists_2025, "formatted": f"{fmt_m(tourists_2025)} ({fmt_pct(tourists_2025 / total_2025)})"},
            {"metric": "2025 excursionists", "value": excursionists_2025, "formatted": f"{fmt_m(excursionists_2025)} ({fmt_pct(excursionists_2025 / total_2025)})"},
            {"metric": "Peak month 2025", "value": int(peak_month.total_nonresident_visitors), "formatted": f"{peak_month.month} ({fmt_int(peak_month.total_nonresident_visitors)})"},
            {"metric": "Lowest month 2025", "value": int(lowest_month.total_nonresident_visitors), "formatted": f"{lowest_month.month} ({fmt_int(lowest_month.total_nonresident_visitors)})"},
        ]
    )
    key_metrics.to_csv(TABLE_DIR / "key_metrics.csv", index=False)

    if not try_matplotlib_charts(monthly, origin, wb_clean):
        save_line_chart(monthly, FIG_DIR / "monthly_visitors_2024_2025.png")
        save_origin_bar(origin, FIG_DIR / "origin_share_2025.png")
        save_mix_chart(origin, FIG_DIR / "visitor_type_mix.png")
        save_historical_chart(wb_clean, FIG_DIR / "world_bank_arrivals_2010_2020.png")

    print("Analysis complete.")
    print(f"Tables: {TABLE_DIR}")
    print(f"Figures: {FIG_DIR}")


if __name__ == "__main__":
    main()
