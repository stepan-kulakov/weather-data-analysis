# weather-data-analysis

A small data analysis project in Python. It downloads three years of daily weather data for Turku, Finland from the free [Open-Meteo](https://open-meteo.com/) archive API, calculates yearly statistics with pandas and draws two charts with matplotlib.

## What it does

- Downloads daily temperature and precipitation data for 2023-2025 and caches it in a CSV file
- Builds a yearly summary: mean temperature, total precipitation, frost days, hot days and days with heavy rain
- Finds the hottest, coldest and rainiest day
- Saves two charts: mean temperature by month and average precipitation by month

## Results

```
Weather in Turku, 2023-01-01 to 2025-12-31 (1096 days)

Yearly summary
      mean_temp  total_precip  frost_days  hot_days  rainy_days
year
2023        6.3         968.9         152        11          28
2024        7.1         942.6         131        17          29
2025        7.7         803.2         107        21          17

Hottest day: 2023-08-07 (30.5 °C)
Coldest day: 2024-01-07 (-22.9 °C)
Rainiest day: 2025-08-01 (40.1 mm)
```

A frost day is a day with a minimum temperature below 0 °C. A hot day is a day with a maximum temperature of 25 °C or more. A rainy day is a day with more than 10 mm of precipitation.

![Mean temperature by month](charts/monthly_temperature.png)

![Average precipitation by month](charts/monthly_precipitation.png)

## Requirements

- Python 3.10 or newer
- pandas, matplotlib, requests (listed in `requirements.txt`)

## How to run (Windows, PowerShell)

```
git clone https://github.com/stepan-kulakov/weather-data-analysis.git
cd weather-data-analysis
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python analysis.py
```

The first run downloads the data into `data/turku_weather.csv`. Later runs use that file.

## How it works

1. `download_weather` requests daily values from the Open-Meteo archive API and turns the JSON into a pandas DataFrame.
2. `load_weather` caches the data in a CSV file, cleans it (removes empty rows, sorts by date) and adds year and month columns.
3. `yearly_summary` uses `groupby` and `agg` to calculate the statistics for each year.
4. `monthly_temperature` and `monthly_precipitation` use `pivot_table` to prepare the data for the charts.
5. The charts are drawn with matplotlib and saved to the `charts` folder.

## Project structure

| File | Purpose |
|---|---|
| `analysis.py` | The whole program: download, analysis, charts |
| `requirements.txt` | Python dependencies |
| `charts/` | The generated charts |
| `.gitignore` | Keeps `.venv/`, `data/` and `__pycache__/` out of Git |

## What I learned

- Loading JSON from a web API into a pandas DataFrame
- Grouping and summarizing data with `groupby`, `agg` and `pivot_table`
- Drawing and saving charts with matplotlib
- Caching downloaded data to avoid repeated requests
- Working with Git and GitHub