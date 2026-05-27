"""Model Guatemala tourism data for forecasting and market segmentation.

Run from the project root:
    python src/model_tourism.py

The project intentionally keeps the modeling code transparent for a data
science class submission. Ridge regression and k-means are implemented with
NumPy so the notebook and scripts can run without adding a heavy ML dependency.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont


PROJECT_ROOT = Path(__file__).resolve().parents[1]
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


def fmt_pct(value: float | int) -> str:
    return f"{value * 100:.1f}%"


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


def draw_label(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    size: int,
    color: str = INK,
    bold: bool = False,
) -> None:
    draw.text(xy, text, font=load_font(size, bold), fill=color)


def design_matrix(frame: pd.DataFrame) -> np.ndarray:
    month = frame["month_number"].to_numpy(dtype=float)
    t = frame["time_index"].to_numpy(dtype=float)
    return np.column_stack(
        [
            np.ones(len(frame)),
            t,
            np.sin(2 * np.pi * month / 12),
            np.cos(2 * np.pi * month / 12),
            (month == 12).astype(float),
            (month == 9).astype(float),
        ]
    )


def ridge_fit(x: np.ndarray, y: np.ndarray, alpha: float) -> np.ndarray:
    penalty = np.eye(x.shape[1])
    penalty[0, 0] = 0.0
    return np.linalg.solve(x.T @ x + alpha * penalty, x.T @ y)


def regression_metrics(actual: np.ndarray, predicted: np.ndarray) -> dict[str, float]:
    errors = actual - predicted
    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors**2)))
    mape = float(np.mean(np.abs(errors / actual)))
    return {"mae": mae, "rmse": rmse, "mape": mape}


def seasonal_naive_predictions(validation: pd.DataFrame, full: pd.DataFrame) -> np.ndarray:
    lookup = {
        (int(row.year), int(row.month_number)): float(row.total_nonresident_visitors)
        for row in full.itertuples(index=False)
    }
    return np.array(
        [
            lookup.get((int(row.year) - 1, int(row.month_number)), np.nan)
            for row in validation.itertuples(index=False)
        ],
        dtype=float,
    )


def scale_features(values: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mean = values.mean(axis=0)
    std = values.std(axis=0)
    std[std == 0] = 1
    return (values - mean) / std, mean, std


def kmeans(values: np.ndarray, k: int, max_iter: int = 100) -> tuple[np.ndarray, np.ndarray, float]:
    order = np.argsort(values[:, 0])
    picks = np.linspace(0, len(values) - 1, k).round().astype(int)
    centroids = values[order[picks]].copy()
    labels = np.zeros(len(values), dtype=int)

    for _ in range(max_iter):
        distances = np.linalg.norm(values[:, None, :] - centroids[None, :, :], axis=2)
        next_labels = distances.argmin(axis=1)
        if np.array_equal(next_labels, labels):
            break
        labels = next_labels
        for cluster in range(k):
            members = values[labels == cluster]
            if len(members):
                centroids[cluster] = members.mean(axis=0)

    inertia = float(np.sum((values - centroids[labels]) ** 2))
    return labels, centroids, inertia


def silhouette_score(values: np.ndarray, labels: np.ndarray) -> float:
    scores = []
    for idx, point in enumerate(values):
        same = values[labels == labels[idx]]
        if len(same) <= 1:
            scores.append(0.0)
            continue
        a = float(np.mean(np.linalg.norm(same - point, axis=1)))
        other_means = []
        for cluster in sorted(set(labels)):
            if cluster == labels[idx]:
                continue
            other = values[labels == cluster]
            if len(other):
                other_means.append(float(np.mean(np.linalg.norm(other - point, axis=1))))
        b = min(other_means) if other_means else 0.0
        scores.append((b - a) / max(a, b) if max(a, b) else 0.0)
    return float(np.mean(scores))


def classify_cluster_profiles(assignments: pd.DataFrame) -> tuple[pd.DataFrame, dict[int, str]]:
    profiles = (
        assignments.groupby("cluster")
        .agg(
            markets=("origin", "count"),
            avg_total_visitors=("total_visitors", "mean"),
            total_visitors=("total_visitors", "sum"),
            avg_share=("share_of_total", "mean"),
            avg_growth=("relative_change", "mean"),
            avg_excursionist_share=("excursionist_share", "mean"),
        )
        .reset_index()
    )

    labels: dict[int, str] = {}
    volume_cluster = int(profiles.sort_values("avg_total_visitors", ascending=False).iloc[0]["cluster"])
    growth_cluster = int(profiles.sort_values("avg_growth", ascending=False).iloc[0]["cluster"])
    short_stay_cluster = int(profiles.sort_values("avg_excursionist_share", ascending=False).iloc[0]["cluster"])

    for cluster in profiles["cluster"]:
        cluster = int(cluster)
        if cluster == volume_cluster:
            labels[cluster] = "Core high-volume market"
        elif cluster == growth_cluster:
            labels[cluster] = "Growth opportunity market"
        elif cluster == short_stay_cluster:
            labels[cluster] = "Short-stay conversion market"
        else:
            labels[cluster] = "Secondary niche market"

    profiles["cluster_label"] = profiles["cluster"].map(labels)
    profiles = profiles[
        [
            "cluster",
            "cluster_label",
            "markets",
            "avg_total_visitors",
            "total_visitors",
            "avg_share",
            "avg_growth",
            "avg_excursionist_share",
        ]
    ]
    return profiles, labels


def analyze_quality(monthly: pd.DataFrame, origin: pd.DataFrame) -> None:
    missing_summary = []
    for dataset_name, frame in [("monthly_visitors", monthly), ("origin_visitors", origin)]:
        for column, missing in frame.isna().sum().items():
            treatment = "No treatment needed"
            if missing:
                treatment = "Documented structural missing value; recompute if used for modeling"
            missing_summary.append(
                {
                    "dataset": dataset_name,
                    "column": column,
                    "missing_values": int(missing),
                    "strategy": treatment,
                }
            )

    quality_summary = pd.DataFrame(missing_summary)
    quality_summary.to_csv(TABLE_DIR / "missing_values_strategy.csv", index=False)

    outlier_rows = []
    monthly_values = monthly["total_nonresident_visitors"]
    q1, q3 = monthly_values.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    for row in monthly.itertuples(index=False):
        is_outlier = row.total_nonresident_visitors < lower or row.total_nonresident_visitors > upper
        outlier_rows.append(
            {
                "dataset": "monthly_visitors",
                "record": f"{row.year}-{row.month}",
                "value": int(row.total_nonresident_visitors),
                "outlier_rule": "1.5 IQR on total_nonresident_visitors",
                "is_outlier": bool(is_outlier),
                "strategy": "Keep as valid seasonality unless source check shows an error",
            }
        )

    market_values = origin[(origin["year"] == 2025) & (origin["category_level"] != "Total")]["total_visitors"]
    q1, q3 = market_values.quantile([0.25, 0.75])
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    for row in origin[(origin["year"] == 2025) & (origin["category_level"] != "Total")].itertuples(index=False):
        is_outlier = row.total_visitors < lower or row.total_visitors > upper
        outlier_rows.append(
            {
                "dataset": "origin_visitors",
                "record": row.origin,
                "value": int(row.total_visitors),
                "outlier_rule": "1.5 IQR on 2025 origin-market total_visitors",
                "is_outlier": bool(is_outlier),
                "strategy": "Treat as business concentration, not an error; keep for market strategy",
            }
        )

    pd.DataFrame(outlier_rows).to_csv(TABLE_DIR / "outlier_analysis.csv", index=False)


def save_forecast_chart(actual: pd.DataFrame, forecast: pd.DataFrame, out: Path) -> None:
    width, height = 1500, 820
    margin_l, margin_r, margin_t, margin_b = 110, 80, 120, 130
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw_label(draw, (margin_l, 40), "Monthly demand forecast", 38, INK, True)
    draw_label(draw, (margin_l, 84), "Actual visitors for 2024-2025 and model forecast for 2026", 22, MUTED)

    all_values = pd.concat(
        [
            actual[["time_index", "total_nonresident_visitors"]].rename(columns={"total_nonresident_visitors": "value"}),
            forecast[["time_index", "predicted_visitors"]].rename(columns={"predicted_visitors": "value"}),
        ]
    )
    max_v = math.ceil(all_values["value"].max() / 50_000) * 50_000
    min_t, max_t = int(all_values["time_index"].min()), int(all_values["time_index"].max())
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b

    for tick in range(0, max_v + 1, 50_000):
        y = margin_t + plot_h - tick / max_v * plot_h
        draw.line((margin_l, y, width - margin_r, y), fill=GRID, width=1)
        draw_label(draw, (28, int(y - 10)), f"{tick // 1000}k", 18, MUTED)

    def point(t: int, value: float) -> tuple[int, int]:
        x = margin_l + (t - min_t) / (max_t - min_t) * plot_w
        y = margin_t + plot_h - value / max_v * plot_h
        return int(x), int(y)

    for year, color in [(2024, GOLD), (2025, GREEN)]:
        group = actual[actual["year"] == year].sort_values("time_index")
        pts = [point(int(row.time_index), float(row.total_nonresident_visitors)) for row in group.itertuples(index=False)]
        draw.line(pts, fill=color, width=5)
        for x, y in pts:
            draw.ellipse((x - 5, y - 5, x + 5, y + 5), fill=color)
        draw_label(draw, (pts[-1][0] + 8, pts[-1][1] - 16), str(year), 20, color, True)

    fpts = [point(int(row.time_index), float(row.predicted_visitors)) for row in forecast.itertuples(index=False)]
    draw.line(fpts, fill=BLUE, width=5)
    for x, y in fpts:
        draw.rectangle((x - 5, y - 5, x + 5, y + 5), fill=BLUE)
    draw_label(draw, (fpts[-1][0] - 95, fpts[-1][1] - 42), "2026 forecast", 20, BLUE, True)

    for row in pd.concat([actual, forecast]).itertuples(index=False):
        if row.month_number in [1, 6, 12]:
            x = margin_l + (int(row.time_index) - min_t) / (max_t - min_t) * plot_w
            label = f"{str(row.year)[-2:]}-{int(row.month_number):02d}"
            draw_label(draw, (int(x - 26), height - margin_b + 34), label, 15, MUTED)

    img.save(out)


def save_validation_chart(validation: pd.DataFrame, out: Path) -> None:
    width, height = 1400, 820
    margin_l, margin_r, margin_t, margin_b = 110, 80, 120, 125
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw_label(draw, (margin_l, 40), "Forecast validation: actual vs. predicted", 38, INK, True)
    draw_label(draw, (margin_l, 84), "Validation period: July-December 2025", 22, MUTED)

    max_v = math.ceil(max(validation["actual"].max(), validation["predicted"].max()) / 50_000) * 50_000
    min_v = 0
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b

    for tick in range(0, max_v + 1, 50_000):
        y = margin_t + plot_h - (tick - min_v) / (max_v - min_v) * plot_h
        draw.line((margin_l, y, width - margin_r, y), fill=GRID, width=1)
        draw_label(draw, (28, int(y - 10)), f"{tick // 1000}k", 18, MUTED)

    xs = np.linspace(margin_l, width - margin_r, len(validation))
    for column, color, label in [("actual", GREEN, "Actual"), ("predicted", BLUE, "Predicted")]:
        pts = []
        for x, row in zip(xs, validation.itertuples(index=False)):
            value = getattr(row, column)
            y = margin_t + plot_h - (value - min_v) / (max_v - min_v) * plot_h
            pts.append((int(x), int(y)))
        draw.line(pts, fill=color, width=5)
        for x, y in pts:
            draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=color)
        draw_label(draw, (pts[-1][0] - 65, pts[-1][1] - 36), label, 22, color, True)

    for x, month in zip(xs, validation["month"]):
        draw_label(draw, (int(x - 28), height - margin_b + 34), month[:3], 17, MUTED)

    img.save(out)


def save_cluster_chart(assignments: pd.DataFrame, out: Path) -> None:
    width, height = 1500, 880
    margin_l, margin_r, margin_t, margin_b = 120, 120, 130, 120
    img = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(img)
    draw_label(draw, (margin_l, 40), "Origin-market segmentation", 38, INK, True)
    draw_label(draw, (margin_l, 84), "K-means clusters using market size, share, growth, and excursionist mix", 22, MUTED)

    x_values = assignments["share_of_total"]
    y_values = assignments["relative_change"]
    x_min, x_max = 0, max(0.5, float(x_values.max()) * 1.1)
    y_min, y_max = min(-0.05, float(y_values.min()) * 1.2), max(0.6, float(y_values.max()) * 1.1)
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b
    colors = {
        "Core high-volume market": GREEN,
        "Growth opportunity market": GOLD,
        "Short-stay conversion market": CORAL,
        "Secondary niche market": BLUE,
    }

    for tick in np.linspace(x_min, x_max, 6):
        x = margin_l + (tick - x_min) / (x_max - x_min) * plot_w
        draw.line((x, margin_t, x, height - margin_b), fill=GRID, width=1)
        draw_label(draw, (int(x - 20), height - margin_b + 25), fmt_pct(tick), 16, MUTED)
    for tick in np.linspace(y_min, y_max, 6):
        y = margin_t + plot_h - (tick - y_min) / (y_max - y_min) * plot_h
        draw.line((margin_l, y, width - margin_r, y), fill=GRID, width=1)
        draw_label(draw, (35, int(y - 10)), fmt_pct(tick), 16, MUTED)

    for row in assignments.sort_values("total_visitors").itertuples(index=False):
        x = margin_l + (row.share_of_total - x_min) / (x_max - x_min) * plot_w
        y = margin_t + plot_h - (row.relative_change - y_min) / (y_max - y_min) * plot_h
        radius = int(8 + 26 * math.sqrt(row.total_visitors / assignments["total_visitors"].max()))
        color = colors.get(row.cluster_label, BLUE)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color, outline=INK, width=2)
        label = row.origin if len(row.origin) <= 18 else row.origin[:16] + "..."
        draw_label(draw, (int(x + radius + 7), int(y - 9)), label, 16, INK, True if row.share_of_total > 0.1 else False)

    draw_label(draw, (margin_l, height - 52), "X-axis: share of 2025 visitors | Y-axis: growth vs. 2024 | Bubble size: total visitors", 18, MUTED)
    img.save(out)


def run_regression_model(monthly: pd.DataFrame) -> None:
    monthly = monthly.sort_values(["year", "month_number"]).copy()
    monthly["time_index"] = (monthly["year"] - monthly["year"].min()) * 12 + monthly["month_number"] - 1
    monthly["tourist_share"] = monthly["tourists"] / monthly["total_nonresident_visitors"]
    monthly["excursionist_share"] = monthly["total_excursionists"] / monthly["total_nonresident_visitors"]
    monthly.to_csv(PROCESSED_DIR / "modeling_monthly_features.csv", index=False)

    train = monthly[monthly["time_index"] <= 17].copy()
    validation = monthly[monthly["time_index"] > 17].copy()
    y_train = train["total_nonresident_visitors"].to_numpy(dtype=float)
    y_val = validation["total_nonresident_visitors"].to_numpy(dtype=float)
    x_train = design_matrix(train)
    x_val = design_matrix(validation)

    model_rows = []
    validation_rows = []
    naive_pred = seasonal_naive_predictions(validation, monthly)
    naive_mask = ~np.isnan(naive_pred)
    naive_metrics = regression_metrics(y_val[naive_mask], naive_pred[naive_mask])
    model_rows.append({"model": "Seasonal naive baseline", "hyperparameter": "previous_year_same_month", **naive_metrics})

    alphas = [0.0, 0.1, 1.0, 10.0, 100.0, 1000.0]
    best = {"alpha": None, "rmse": float("inf"), "coef": None, "pred": None}
    for alpha in alphas:
        coef = ridge_fit(x_train, y_train, alpha)
        pred = x_val @ coef
        metrics = regression_metrics(y_val, pred)
        model_name = "Linear regression" if alpha == 0 else "Ridge regression"
        model_rows.append({"model": model_name, "hyperparameter": f"alpha={alpha}", **metrics})
        if metrics["rmse"] < best["rmse"]:
            best = {"alpha": alpha, "rmse": metrics["rmse"], "coef": coef, "pred": pred}

    comparison = pd.DataFrame(model_rows).sort_values("rmse").reset_index(drop=True)
    comparison.to_csv(TABLE_DIR / "regression_model_comparison.csv", index=False)
    comparison[comparison["model"].isin(["Linear regression", "Ridge regression"])].to_csv(
        TABLE_DIR / "regression_hyperparameter_tuning.csv",
        index=False,
    )

    for row, pred, naive in zip(validation.itertuples(index=False), best["pred"], naive_pred):
        validation_rows.append(
            {
                "year": int(row.year),
                "month": row.month,
                "month_number": int(row.month_number),
                "actual": int(row.total_nonresident_visitors),
                "predicted": int(round(pred)),
                "absolute_error": int(round(abs(row.total_nonresident_visitors - pred))),
                "seasonal_naive_prediction": int(round(naive)) if not np.isnan(naive) else np.nan,
                "selected_model_alpha": best["alpha"],
            }
        )
    validation_output = pd.DataFrame(validation_rows)
    validation_output.to_csv(TABLE_DIR / "forecast_validation_results.csv", index=False)

    future = pd.DataFrame(
        {
            "year": [2026] * 12,
            "month_number": list(range(1, 13)),
            "month": [
                "January",
                "February",
                "March",
                "April",
                "May",
                "June",
                "July",
                "August",
                "September",
                "October",
                "November",
                "December",
            ],
        }
    )
    future["time_index"] = (future["year"] - monthly["year"].min()) * 12 + future["month_number"] - 1
    final_coef = ridge_fit(design_matrix(monthly), monthly["total_nonresident_visitors"].to_numpy(dtype=float), float(best["alpha"]))
    future["predicted_visitors"] = np.maximum(design_matrix(future) @ final_coef, 0).round().astype(int)
    future["selected_model"] = "Linear regression" if best["alpha"] == 0 else "Ridge regression"
    future["selected_alpha"] = best["alpha"]
    future.to_csv(TABLE_DIR / "forecast_2026_monthly.csv", index=False)

    save_forecast_chart(monthly, future, FIG_DIR / "forecast_2026_monthly.png")
    save_validation_chart(validation_output, FIG_DIR / "forecast_validation_results.png")


def run_market_clustering(origin: pd.DataFrame) -> None:
    candidates = origin[
        (origin["year"] == 2025)
        & (~origin["category_level"].isin(["Total", "Region"]))
        & (origin["total_visitors"] > 0)
    ].copy()
    candidates["excursionist_share"] = candidates["excursionists"] / candidates["total_visitors"]
    candidates["log_total_visitors"] = np.log1p(candidates["total_visitors"])

    feature_cols = ["log_total_visitors", "share_of_total", "relative_change", "excursionist_share"]
    scaled, mean, std = scale_features(candidates[feature_cols].to_numpy(dtype=float))
    candidates.to_csv(PROCESSED_DIR / "origin_market_features.csv", index=False)

    tuning_rows = []
    best = {"k": None, "score": -999.0, "labels": None, "inertia": None}
    for k in [2, 3, 4]:
        labels, _, inertia = kmeans(scaled, k=k)
        score = silhouette_score(scaled, labels)
        tuning_rows.append({"model": "K-means", "hyperparameter": f"k={k}", "k": k, "inertia": inertia, "silhouette_score": score})
        if score > best["score"]:
            best = {"k": k, "score": score, "labels": labels, "inertia": inertia}

    tuning = pd.DataFrame(tuning_rows).sort_values("silhouette_score", ascending=False)
    tuning.to_csv(TABLE_DIR / "clustering_hyperparameter_tuning.csv", index=False)

    candidates["cluster"] = best["labels"]
    profiles, labels = classify_cluster_profiles(candidates)
    candidates["cluster_label"] = candidates["cluster"].map(labels)
    candidates["selected_k"] = best["k"]
    candidates[
        [
            "origin",
            "category_level",
            "total_visitors",
            "share_of_total",
            "relative_change",
            "excursionist_share",
            "cluster",
            "cluster_label",
            "selected_k",
        ]
    ].sort_values(["cluster_label", "total_visitors"], ascending=[True, False]).to_csv(
        TABLE_DIR / "market_cluster_assignments.csv",
        index=False,
    )
    profiles.to_csv(TABLE_DIR / "cluster_profiles.csv", index=False)

    save_cluster_chart(candidates, FIG_DIR / "market_clusters.png")


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)

    monthly = pd.read_csv(PROCESSED_DIR / "monthly_visitors_clean.csv")
    origin = pd.read_csv(PROCESSED_DIR / "origin_visitors_clean.csv")

    analyze_quality(monthly, origin)
    run_regression_model(monthly)
    run_market_clustering(origin)

    print("Modeling complete.")
    print(f"Tables: {TABLE_DIR}")
    print(f"Figures: {FIG_DIR}")


if __name__ == "__main__":
    main()
