import calendar
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import requests

API_URL = "https://archive-api.open-meteo.com/v1/archive"
LATITUDE = 60.45
LONGITUDE = 22.27
START_DATE = "2023-01-01"
END_DATE = "2025-12-31"
TIMEOUT_SECONDS = 30
FROST_LIMIT = 0
HOT_LIMIT = 25
HEAVY_RAIN_LIMIT = 10

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "turku_weather.csv"
CHARTS_DIR = BASE_DIR / "charts"


def download_weather() -> pd.DataFrame:
    response = requests.get(
        API_URL,
        params={
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "start_date": START_DATE,
            "end_date": END_DATE,
            "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum",
            "timezone": "Europe/Helsinki",
        },
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    daily = response.json()["daily"]
    return pd.DataFrame(daily).rename(
        columns={
            "time": "date",
            "temperature_2m_mean": "temp_mean",
            "temperature_2m_max": "temp_max",
            "temperature_2m_min": "temp_min",
            "precipitation_sum": "precip",
        }
    )


def load_weather() -> pd.DataFrame:
    if DATA_PATH.exists():
        df = pd.read_csv(DATA_PATH)
    else:
        df = download_weather()
        DATA_PATH.parent.mkdir(exist_ok=True)
        df.to_csv(DATA_PATH, index=False)

    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna().sort_values("date").reset_index(drop=True)
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    return df


def yearly_summary(df: pd.DataFrame) -> pd.DataFrame:
    summary = df.groupby("year").agg(
        mean_temp=("temp_mean", "mean"),
        total_precip=("precip", "sum"),
        frost_days=("temp_min", lambda values: (values < FROST_LIMIT).sum()),
        hot_days=("temp_max", lambda values: (values >= HOT_LIMIT).sum()),
        rainy_days=("precip", lambda values: (values > 10).sum())
    )
    return pd.DataFrame(summary)


def monthly_temperature(df: pd.DataFrame) -> pd.DataFrame:
    table = df.pivot_table(
        index="month", columns="year", values="temp_mean", aggfunc="mean"
    )
    return pd.DataFrame(table)


def monthly_precipitation(df: pd.DataFrame) -> pd.Series:
    totals = df.pivot_table(
        index="month", columns="year", values="precip", aggfunc="sum"
    )
    return pd.Series(totals.mean(axis=1))


def month_labels() -> list[str]:
    return [calendar.month_abbr[month] for month in range(1, 13)]


def plot_monthly_temperature(monthly: pd.DataFrame, path: Path) -> None:
    ax = monthly.plot(marker="o", figsize=(9, 5))
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_labels())
    ax.set_xlabel("Month")
    ax.set_ylabel("Mean temperature (°C)")
    ax.set_title("Turku: mean daily temperature by month")
    ax.grid(True, alpha=0.3)
    ax.legend(title="Year")
    ax.figure.tight_layout()
    ax.figure.savefig(path, dpi=150)
    plt.close(ax.figure)


def plot_monthly_precipitation(monthly: pd.Series, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(list(monthly.index), list(monthly))
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_labels())
    ax.set_xlabel("Month")
    ax.set_ylabel("Precipitation (mm)")
    ax.set_title("Turku: average monthly precipitation")
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def print_report(df: pd.DataFrame) -> None:
    first = df["date"].min().date()
    last = df["date"].max().date()
    print(f"Weather in Turku, {first} to {last} ({len(df)} days)")
    print()

    print("Yearly summary")
    print(yearly_summary(df).round(1).to_string())
    print()

    hottest = df.loc[df["temp_max"].idxmax()]
    coldest = df.loc[df["temp_min"].idxmin()]
    rainiest = df.loc[df["precip"].idxmax()]
    print(f"Hottest day: {hottest['date'].date()} ({hottest['temp_max']:.1f} °C)")
    print(f"Coldest day: {coldest['date'].date()} ({coldest['temp_min']:.1f} °C)")
    print(f"Rainiest day: {rainiest['date'].date()} ({rainiest['precip']:.1f} mm)")


def main() -> None:
    try:
        df = load_weather()
    except requests.exceptions.RequestException as error:
        print(f"Could not download the data: {error}")
        return

    print_report(df)

    CHARTS_DIR.mkdir(exist_ok=True)
    plot_monthly_temperature(monthly_temperature(df), CHARTS_DIR / "monthly_temperature.png")
    plot_monthly_precipitation(monthly_precipitation(df), CHARTS_DIR / "monthly_precipitation.png")
    print()
    print(f"Charts saved to {CHARTS_DIR}")


if __name__ == "__main__":
    main()