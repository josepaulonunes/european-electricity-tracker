import pandas as pd

# Country name of each market zone, from south-west to north-east
zones = {
    "PT": "Portugal", "ES": "Spain", "FR": "France", "BE": "Belgium", "NL": "Netherlands", "IE_SEM": "Ireland",
    "DE_LU": "Germany", "AT": "Austria", "CH": "Switzerland", "IT_NORD": "Italy (North)", "SI": "Slovenia",
    "HR": "Croatia", "HU": "Hungary", "SK": "Slovakia", "CZ": "Czechia", "PL": "Poland", "RO": "Romania",
    "BG": "Bulgaria", "GR": "Greece", "DK_1": "Denmark (West)", "NO_1": "Norway (Oslo)",
    "SE_3": "Sweden (Stockholm)", "FI": "Finland", "EE": "Estonia", "LV": "Latvia", "LT": "Lithuania",
}

# Zones with good solar data (ENTSO-E only has a small part of Dutch solar)
solar_zones = ["PT", "ES", "FR", "DE_LU", "IT_NORD", "BE", "PL", "AT", "DK_1", "FI", "GR", "HU", "RO", "CZ"]

# Read the hourly data and move it to Central European time, the time of the market
prices = pd.read_csv("data/europe_prices.csv", index_col="time_utc")
production = pd.read_csv("data/europe_production.csv", index_col="time_utc")
prices.index = pd.to_datetime(prices.index, utc=True).tz_convert("Europe/Brussels")
production.index = pd.to_datetime(production.index, utc=True).tz_convert("Europe/Brussels")

# 1. Prices of the latest day with at least 15 markets, one row per country (the table on my site reads this file)
recent = prices.tail(24 * 10)
recent_days = recent.index.strftime("%Y-%m-%d")
markets_per_day = (recent.groupby(recent_days).count() >= 20).sum(axis=1)
last_day = markets_per_day[markets_per_day >= 15].index.max()
latest = recent[recent_days == last_day]
latest = latest.groupby(latest.index.hour).mean()[list(zones)].rename(columns=zones).T
latest.insert(0, "date", last_day)
latest.to_csv("data/latest_day.csv", index_label="country", float_format="%.1f")

# 2. One row per country and year: average price, negative hours, gap inside the day and solar capture rate
rows = []
for zone in zones:
    for year in range(2019, prices.index.year.max() + 1):
        all_hours = prices.loc[prices.index.year == year, zone]
        price = all_hours.dropna()

        # Skip years with too many missing prices, and a new year until it has 3 months
        if len(price) < 0.95 * len(all_hours) or len(all_hours) < 24 * 90:
            continue

        # Gap inside the day: average of the 4 most expensive hours minus average of the 4 cheapest
        ordered = price.sort_values()
        day = ordered.index.strftime("%Y-%m-%d")
        cheap = ordered.groupby(day).head(4).mean()
        expensive = ordered.groupby(day).tail(4).mean()
        gap = expensive - cheap

        # Solar capture rate: price received by solar as % of the average price
        # (only for years with solar data almost every day)
        capture = None
        if zone in solar_zones:
            solar = production[zone + "_solar"].reindex(price.index)
            days_with_solar = (solar.resample("D").max() > 0).mean()
            if days_with_solar > 0.95:
                capture = (price * solar).sum() / solar.sum() / price[solar.notna()].mean() * 100

        rows.append({
            "country": zones[zone],
            "year": year,
            "average_price": round(price.mean(), 1),
            "negative_hours": (price < 0).sum(),
            "price_gap": gap,
            "solar_capture_rate": capture,
        })
pd.DataFrame(rows).round(1).to_csv("data/yearly.csv", index=False)

print("Tables ready, latest day:", last_day)
