# European Electricity Tracker

Hourly electricity prices in 26 European markets since 2019, updated every day.

[Live app](https://european-electricity-tracker.streamlit.app/) | [Project page](https://josepaulonunes.github.io/electricity-tracker/)

![Every market on 5 April 2026, hour by hour](figures/card.png)

I started this while working at ERSE, the Portuguese energy regulator. Negative prices and the falling value of solar kept coming up, and I wanted to see how big they are across Europe.

## What I found

The 2026 numbers go up to 21 December.

**More hours below zero in the south, fewer in the north.** From 2025 to 2026 they went from 555 to 725 in Spain, from 200 to 581 in Portugal and from 115 to 522 in Greece. In the Nordic and Baltic markets they fell from 1,847 to 539.

![Hours below zero in 2025 and 2026](figures/negative_hours.png)

**Solar earns a little more than half the average price.** In 2019 it earned 92% to 102%. In 2026 it is 50% to 63% in most countries. Northern Italy (81%) and Finland (72%) are higher.

![What solar earns, 2019 to 2026](figures/solar_capture.png)

**Prices swing more inside the day.** In the typical country, the gap between the 4 most expensive and the 4 cheapest hours went from 24 to 121 €/MWh since 2019.

## Do they hold?

I tested each one in a second way, in notebook 06.

- **Hours below zero:** in the south most are only just below zero. Counting only prices below -1 €/MWh, Portugal and Greece still go up, but Spain goes down, from 267 to 212. The fall in the north holds.
- **Solar:** part of it is the season, because solar produces more in the cheaper months. Against the average of the same month it still earns only 53% to 66% in most countries.
- **Gap:** prices are higher now, but the gap also grew as a share of the price, from 57% to 97%.
- **Data:** until September 2025 the Portuguese prices are equal to the ones from REN, hour by hour.

## Limits

- Italy, Denmark, Sweden and Norway have several market zones, and I use one of each.
- Since October 2025 the market has 15-minute prices. I average them into hours, which hides some negative ones.
- Poland, Romania and Bulgaria start later, because their first years are in local currency.
- What solar earns does not include subsidies or contracts.

## Files

    update_europe.py    downloads what is missing from ENTSO-E, twice a day with GitHub Actions
    build_tables.py     makes the yearly table and the latest day
    app.py              the Streamlit app
    make_figures.py     the charts above
    notebooks/          01 to 03 Portugal (REN and OMIE, with SQL and a regression), 04 and 05 Europe, 06 checks

To run the app, install `requirements.txt` and use `streamlit run app.py`. To download data you need a free ENTSO-E token in `entsoe_token.txt`.

José Sá Nunes. Personal project using public data. Views are my own.
