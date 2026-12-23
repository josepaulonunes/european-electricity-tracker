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

# Neighbours connected by land or by a cable
borders = [
    ("PT", "ES"), ("ES", "FR"), ("FR", "BE"), ("FR", "DE_LU"), ("FR", "CH"), ("FR", "IT_NORD"),
    ("BE", "NL"), ("BE", "DE_LU"), ("NL", "DE_LU"), ("DE_LU", "AT"), ("DE_LU", "CH"), ("DE_LU", "CZ"),
    ("DE_LU", "PL"), ("DE_LU", "DK_1"), ("AT", "CH"), ("AT", "CZ"), ("AT", "HU"), ("AT", "SI"),
    ("AT", "IT_NORD"), ("CH", "IT_NORD"), ("IT_NORD", "SI"), ("SI", "HR"), ("SI", "HU"), ("HR", "HU"),
    ("CZ", "SK"), ("CZ", "PL"), ("PL", "SK"), ("SK", "HU"), ("HU", "RO"), ("RO", "BG"), ("BG", "GR"),
    ("PL", "LT"), ("LT", "LV"), ("LV", "EE"), ("EE", "FI"), ("FI", "SE_3"), ("SE_3", "NO_1"), ("SE_3", "DK_1"),
]

# Read the hourly data and move it to Central European time, the time of the market
prices = pd.read_csv("data/europe_prices.csv", index_col="time_utc")
production = pd.read_csv("data/europe_production.csv", index_col="time_utc")
prices.index = pd.to_datetime(prices.index, utc=True).tz_convert("Europe/Brussels")
production.index = pd.to_datetime(production.index, utc=True).tz_convert("Europe/Brussels")

# 1. Prices of the latest day with at least 20 markets, one row per country (the table on my site reads this file)
recent = prices.tail(24 * 10)
recent_days = recent.index.strftime("%Y-%m-%d")
markets_per_day = (recent.groupby(recent_days).count() >= 20).sum(axis=1)
last_day = markets_per_day[markets_per_day >= 20].index.max()
latest = recent[recent_days == last_day]
latest = latest.groupby(latest.index.hour).mean()[list(zones)].rename(columns=zones).T
latest.insert(0, "date", last_day)
latest.to_csv("data/latest_day.csv", index_label="country", float_format="%.1f")

# 2. One row per country and year: average price, negative hours, solar capture rate and battery margin
rows = []
for zone in zones:
    for year in range(2019, prices.index.year.max() + 1):
        all_hours = prices.loc[prices.index.year == year, zone]
        price = all_hours.dropna()

        # Skip years with too many missing prices
        if len(price) < 0.95 * len(all_hours):
            continue

        # Battery of 1 MW and 4 MWh: buys the 4 cheapest hours of each day and sells the 4 most expensive,
        # losing 15% of the energy. If the day would lose money, it stays idle.
        ordered = price.sort_values()
        day = ordered.index.strftime("%Y-%m-%d")
        cost = ordered.groupby(day).head(4)
        cost = cost.groupby(cost.index.strftime("%Y-%m-%d")).sum()
        revenue = ordered.groupby(day).tail(4) * 0.85
        revenue = revenue.groupby(revenue.index.strftime("%Y-%m-%d")).sum()
        margin = (revenue - cost).clip(lower=0).mean() * 365 / 1000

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
            "solar_capture_rate": capture,
            "battery_margin": margin,
        })
pd.DataFrame(rows).round(1).to_csv("data/yearly.csv", index=False)

# 3. Share of hours in which two neighbours had almost the same price (less than 1 €/MWh apart)
rows = []
for a, b in borders:
    gap = (prices[a] - prices[b]).abs().dropna()
    for year in range(2019, prices.index.year.max() + 1):
        gap_year = gap[gap.index.year == year]
        if len(gap_year) < 0.95 * (prices.index.year == year).sum():
            continue
        rows.append({
            "border": zones[a] + " / " + zones[b],
            "year": year,
            "same_price": round((gap_year < 1).mean() * 100, 1),
        })
pd.DataFrame(rows).to_csv("data/borders.csv", index=False)

print("Tables ready, latest day:", last_day)
