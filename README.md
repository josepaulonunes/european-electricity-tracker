# Electricity Prices in Europe

Hourly electricity prices in 26 European markets since 2019, updated every day.

[Live app](https://european-electricity-tracker.streamlit.app/) | [Project page](https://josepaulonunes.github.io/electricity-tracker/)

![Every market on 5 April 2026, hour by hour](figures/card.png)

I started this while working at ERSE, the Portuguese energy regulator. Negative prices and the falling value of solar kept coming up, and I wanted to see how big they are across Europe.

## What I found

The 2026 numbers go up to 21 December. Notebook 06 tests each result in a second way.

### More hours below zero in the south

From 2025 to 2026 they went from 555 to 725 in Spain, from 200 to 581 in Portugal and from 115 to 522 in Greece. None of the three had any in 2023.

Most are only just below zero. Counting only prices below -1 €/MWh, Portugal and Greece still go up, but Spain goes down, from 267 to 212.

In the Nordic and Baltic markets they fell from 1,847 to 539. That is only one year, after three high ones, so I would not call it a trend.

![Hours below zero in 2025 and 2026](figures/negative_hours.png)

### Solar earns a little more than half the average price

In 2019 it earned 92% to 102%. In 2026 it is 50% to 63% in most countries. Northern Italy (81%) and Finland (72%) are higher. Taking the seasons out changes it little: 53% to 66% in most countries.

![What solar earns, 2019 to 2026](figures/solar_capture.png)

### Prices swing more inside the day

In the typical country, the gap between the 4 most expensive and the 4 cheapest hours went from 24 to 121 €/MWh since 2019. Prices are higher now, but the gap also grew as a share of the price, from 57% to 97%.

## Data and limits

- Prices and production come from ENTSO-E. Until September 2025 the Portuguese prices are equal to the ones from REN, hour by hour.
- Italy, Denmark, Sweden and Norway have several market zones, and I use one of each.
- Since October 2025 the market has 15-minute prices. I average them into hours, which hides some negative ones.
- Poland, Romania and Bulgaria start later, because their first years are in local currency.
- What solar earns does not include subsidies or contracts.
- The wind and solar data is also used by [GitHub's Eye View](https://github.com/JohnnyTheTank/githubs-eye-view), a map of open data projects.

## Files

    update_europe.py    downloads what is missing, twice a day with GitHub Actions
    build_tables.py     makes the yearly table and the latest day
    app.py              the Streamlit app
    make_figures.py     the charts above
    notebooks/          01 to 03 Portugal (SQL and a regression), 04 and 05 Europe, 06 checks

To run the app, install `requirements.txt` and use `streamlit run app.py`. To download data you need a free ENTSO-E token in `entsoe_token.txt`.

José Sá Nunes. Personal project using public data. Views are my own.
