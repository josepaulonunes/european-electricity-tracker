import os
import pandas as pd
from entsoe import EntsoePandasClient

# Connect to the ENTSO-E API (on GitHub the token comes from a secret, on the computer from the file)
token = os.environ.get("ENTSOE_TOKEN")
if token is None:
    token = open("entsoe_token.txt").read().strip()
client = EntsoePandasClient(api_key=token, timeout=30, retry_count=2, retry_delay=5)

# Zones with prices and zones with production
price_zones = ["PT", "ES", "FR", "BE", "NL", "DE_LU", "AT", "CH", "IT_NORD", "PL", "CZ", "SK", "HU",
               "SI", "HR", "RO", "BG", "GR", "DK_1", "SE_3", "NO_1", "FI", "EE", "LV", "LT", "IE_SEM"]
production_zones = ["PT", "ES", "FR", "DE_LU", "IT_NORD", "NL", "BE", "PL", "AT",
                    "DK_1", "FI", "GR", "HU", "RO", "CZ"]

# Read the European files that are already saved
prices = pd.read_csv("data/europe_prices.csv", index_col="time_utc")
production = pd.read_csv("data/europe_production.csv", index_col="time_utc")
prices.index = pd.to_datetime(prices.index, utc=True)
production.index = pd.to_datetime(production.index, utc=True)

# Download the prices again from 3 days before the last saved day, to fill any gaps
today = pd.Timestamp.today(tz="Europe/Brussels").normalize()
start_prices = prices.index.max().tz_convert("Europe/Brussels").normalize() - pd.Timedelta(days=3)


# Solar, wind and consumption of one zone between two dates, as hourly values in UTC
def download_production(zone, start, end):
    generation = client.query_generation(zone, start=start, end=end)
    if isinstance(generation.columns, pd.MultiIndex):
        generation = generation.xs("Actual Aggregated", axis=1, level=1)
    generation = generation.resample("h").mean()
    load = client.query_load(zone, start=start, end=end).resample("h").mean()

    table = pd.DataFrame(index=generation.index)
    table[zone + "_solar"] = 0
    table[zone + "_wind"] = 0
    if "Solar" in generation.columns:
        table[zone + "_solar"] = generation["Solar"]
    if "Wind Onshore" in generation.columns:
        table[zone + "_wind"] = generation["Wind Onshore"].fillna(0)
    if "Wind Offshore" in generation.columns:
        table[zone + "_wind"] = table[zone + "_wind"] + generation["Wind Offshore"].fillna(0)
    table[zone + "_load"] = load["Actual Load"]
    return table.tz_convert("UTC")


# 1. New prices for every zone, until tomorrow
columns = []
for zone in price_zones:
    try:
        price = client.query_day_ahead_prices(zone, start=start_prices, end=today + pd.Timedelta(days=2))
        columns.append(price.resample("h").mean().tz_convert("UTC").rename(zone))
        print(zone, "prices done")
    except Exception as error:
        print(zone, "prices failed:", error)
if len(columns) > 0:
    new_prices = pd.concat(columns, axis=1)
    prices = new_prices.combine_first(prices)[prices.columns]

# Remove the first years of Poland, Romania and Bulgaria, which ENTSO-E has in local currency and not in euros
prices.loc[prices.index < "2019-11-19 23:00+00:00", "PL"] = None
prices.loc[prices.index < "2021-06-17 22:00+00:00", "RO"] = None
prices.loc[prices.index < "2022-01-21 23:00+00:00", "BG"] = None

# Save the prices now, so a slow download of the production doesn't lose them
prices.index.name = "time_utc"
prices.to_csv("data/europe_prices.csv", float_format="%.2f")
print("Prices saved until", prices.index.max())

# 2. New solar, wind and consumption, until yesterday, saving after each zone
for zone in production_zones:
    # Start 3 days before the last complete hour of this zone, or 60 days ago at most
    columns = [zone + "_solar", zone + "_wind", zone + "_load"]
    last_hour = production[columns].dropna().index.max().tz_convert("Europe/Brussels").normalize()
    start = max(last_hour - pd.Timedelta(days=3), today - pd.Timedelta(days=60))
    try:
        table = download_production(zone, start, today)
        production = table.combine_first(production)[production.columns]
        production.index.name = "time_utc"
        production.to_csv("data/europe_production.csv", float_format="%.0f")
        print(zone, "production done")
    except Exception as error:
        print(zone, "production failed:", error)
