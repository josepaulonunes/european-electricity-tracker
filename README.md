# European Electricity Tracker

Hourly day-ahead electricity prices for 26 European markets since 2019, updated every afternoon with tomorrow's prices.

**Live app:** [european-electricity-tracker.streamlit.app](https://european-electricity-tracker.streamlit.app/)

![Every market on 5 April 2026, hour by hour](figures/card.png)

## Why I built this

I started this while working at ERSE, Portugal's energy regulator, where the same topics kept coming up: negative prices, solar losing value, batteries. I wanted to see how big these effects really are across Europe, using public data and my own code.

## What's in the app

* **One day:** every market and every hour in one table of colours, for any day since 2019.
* **One country:** the latest prices hour by hour, how the average day changed over the years, and how wind and solar move the price.
* **What changed:** any two years side by side, for negative hours, average price, the value of solar, the value of a battery and how often neighbours share the same price.

## What I found

All 2026 numbers go up to 21 December.

**Negative prices moved south.** Adding up the 26 markets there were 829 negative hours in 2019, 7,744 in 2025 and 6,413 in 2026. The total fell, but Spain went from 555 to 725, Portugal from 200 to 581 and Greece from 115 to 522. In the Nordic and Baltic markets they fell from 1,847 to 539.

![Hours with a negative price, 2025 and 2026](figures/negative_hours.png)

**Solar earns about half the average price.** In 2019 it earned 92% to 102% of it. In 2026 most countries are between 50% and 63%, because all solar panels produce at the same hours. Northern Italy is the main exception, at 81%.

![Solar capture rate since 2019](figures/solar_capture.png)

**Neighbours share a price less often.** In 2019 the typical pair of neighbours was less than 1 €/MWh apart in 51% of the hours. In 2026 it is 25%. Portugal and Spain, and Lithuania and Latvia, still share a price about 90% of the time.

![Hours with the same price as the neighbour, 2019 and 2026](figures/same_price.png)

## Data

Everything comes from the **ENTSO-E Transparency Platform**, through the `entsoe-py` package: prices for 26 bidding zones, and solar, wind and consumption for the 15 largest.

* Countries with several market zones are shown with one of them: Northern Italy, Western Denmark (DK1), Stockholm (SE3) and Oslo (NO1). Germany includes Luxembourg.
* ENTSO-E has the first years of Poland, Romania and Bulgaria in local currency, so I leave out Poland before 20 November 2019, Romania before 18 June 2021 and Bulgaria before 22 January 2022. A year only counts when at least 95% of its hours have a price.
* Solar needs data on at least 95% of the days of the year. Dutch solar is left out because ENTSO-E only has a small part of it.

## How it works

1. `update_europe.py` downloads the newest prices and production.
2. `build_tables.py` turns them into three small files: `latest_day.csv`, `yearly.csv` and `borders.csv`.
3. GitHub Actions runs both every afternoon and commits the new data.
4. `app.py` is the Streamlit app. The page on my site reads `latest_day.csv` directly.
5. `make_figures.py` makes the charts in this README.

The notebooks show how the project grew. 01 to 04 are the first version, only about Portugal, with data from REN and OMIE up to December 2026. They include a regression of the hourly price on wind and solar. 05 to 08 are the extension to Europe. Some of their numbers for Poland, Romania and Bulgaria before 2022 are in local currency, which I only noticed later and fixed in the scripts above.

## Limits

* Since October 2025 the market uses 15-minute prices. I average them into hours, so the latest negative hours are a bit undercounted, and two neighbours share a price a bit less often than before. Most of that fall came earlier: it was already 34% in 2024.
* The battery is 1 MW with 4 hours of storage. It buys in the 4 cheapest hours of the day and sells in the 4 most expensive, losing 15% of the energy, and stays idle when that would lose money. It ignores the order of the hours, grid fees, wear and the cost of the battery, so the number is a ceiling.
* The solar capture rate uses market prices only, without subsidies or contracts.

## Run it yourself

```
pip install -r requirements.txt
streamlit run app.py
```

To download new data you need a free ENTSO-E API token, saved in a file called `entsoe_token.txt`. That file is in `.gitignore`, so it never goes to GitHub.

## Author

José Sá Nunes. Personal project using public data. Views are my own.
