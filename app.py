import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="European electricity prices", layout="wide")

# Colours: one step for every 50 €/MWh, and blue only for prices below zero
price_colours = ["#3f7cc4", "#fdf4d3", "#fbdd8f", "#f6b354", "#e67f3c", "#c94d2c", "#972820", "#5a1014"]
blue = "#0066cc"
grey = "#9aa3ad"

# The colour scale in the format Plotly needs: each colour covers one step
price_scale = []
for i, colour in enumerate(price_colours):
    price_scale.append([i / 8, colour])
    price_scale.append([(i + 1) / 8, colour])

# Market zones and their names, from south-west to north-east
zones = {
    "PT": "Portugal", "ES": "Spain", "FR": "France", "BE": "Belgium", "NL": "Netherlands", "IE_SEM": "Ireland",
    "DE_LU": "Germany", "AT": "Austria", "CH": "Switzerland", "IT_NORD": "Italy (North)", "SI": "Slovenia",
    "HR": "Croatia", "HU": "Hungary", "SK": "Slovakia", "CZ": "Czechia", "PL": "Poland", "RO": "Romania",
    "BG": "Bulgaria", "GR": "Greece", "DK_1": "Denmark (West)", "NO_1": "Norway (Oslo)",
    "SE_3": "Sweden (Stockholm)", "FI": "Finland", "EE": "Estonia", "LV": "Latvia", "LT": "Lithuania",
}

# Zones with good wind and solar data (ENTSO-E only has a small part of Dutch solar)
solar_zones = ["PT", "ES", "FR", "DE_LU", "IT_NORD", "BE", "PL", "AT", "DK_1", "FI", "GR", "HU", "RO", "CZ"]


# Read the data (kept in memory for one hour)
@st.cache_data(ttl=3600)
def load_data():
    prices = pd.read_csv("data/europe_prices.csv", index_col="time_utc")
    prices.index = pd.to_datetime(prices.index, utc=True).tz_convert("Europe/Brussels")
    prices = prices[list(zones)].rename(columns=zones)
    production = pd.read_csv("data/europe_production.csv", index_col="time_utc")
    production.index = pd.to_datetime(production.index, utc=True).tz_convert("Europe/Brussels")
    yearly = pd.read_csv("data/yearly.csv")
    borders = pd.read_csv("data/borders.csv")
    return prices, production, yearly, borders


# Same simple look for every chart
def show_chart(fig, height):
    fig.update_layout(
        height=height, margin=dict(l=0, r=0, t=30, b=0), dragmode=False,
        font=dict(family="Helvetica, Arial, sans-serif", size=13, color="#333"),
        paper_bgcolor="white", plot_bgcolor="white",
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom"),
    )
    st.plotly_chart(fig, config={"displayModeBar": False})


# Two dots per row (one for each year), joined by a line, so the change is easy to see
def change_chart(table, first_year, last_year, unit):
    table = table[[first_year, last_year]].dropna().sort_values(last_year)
    fig = go.Figure()
    for name in table.index:
        fig.add_scatter(x=[table.loc[name, first_year], table.loc[name, last_year]], y=[name, name],
                        mode="lines", line=dict(color="#d5d9de", width=3), showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=table[first_year], y=table.index, mode="markers", name=str(first_year),
                    marker=dict(color=grey, size=9))
    fig.add_scatter(x=table[last_year], y=table.index, mode="markers", name=str(last_year),
                    marker=dict(color=blue, size=11))
    fig.update_xaxes(title=unit, gridcolor="#eee", zeroline=False)
    fig.update_yaxes(showgrid=False, dtick=1)
    show_chart(fig, 90 + 24 * len(table))


prices, production, yearly, borders = load_data()
years = sorted(yearly["year"].unique(), reverse=True)

# Latest day with prices for at least 20 markets (usually tomorrow)
recent = prices.tail(24 * 10)
markets_per_day = (recent.groupby(recent.index.date).count() >= 20).sum(axis=1)
last_day = markets_per_day[markets_per_day >= 20].index.max()

st.title("European electricity prices")
st.write("What power costs in 26 markets, hour by hour, since 2019.")

# Say it clearly when the daily update is late
if last_day < pd.Timestamp.today(tz="Europe/Brussels").date():
    st.warning(f"The daily update is late. The latest prices here are for {last_day.strftime('%d %B %Y')}.")

tab_day, tab_country, tab_change, tab_about = st.tabs(["One day", "One country", "What changed", "About the data"])

# 1. One day: every market and every hour in one table of colours
with tab_day:
    day = st.date_input("Pick a date", last_day, min_value=pd.Timestamp("2019-01-01").date(), max_value=last_day,
                        format="DD/MM/YYYY")
    day_prices = prices[prices.index.date == day]
    day_prices = day_prices.groupby(day_prices.index.hour).mean().dropna(axis=1, how="all")

    if len(day_prices.columns) == 0:
        st.info("There are no prices for this day. Try another one.")
    else:
        average = day_prices.mean()
        negative = int((day_prices < 0).sum().sum())
        st.subheader(day.strftime("%A, %d %B %Y"))
        st.write(f"{average.idxmin()} was the cheapest at {average.min():.0f} €/MWh and {average.idxmax()} "
                 f"the most expensive at {average.max():.0f} €/MWh. "
                 f"Hours below zero, all markets added up: {negative}.")

        labels = [f"{country}  <b>{average[country]:.0f}</b>" for country in day_prices.columns]
        fig = go.Figure(go.Heatmap(
            z=day_prices.T.values, x=day_prices.index, y=labels, zmin=-50, zmax=350,
            colorscale=price_scale, xgap=1, ygap=1,
            colorbar=dict(title="€/MWh", orientation="h", y=-0.02, yanchor="top", thickness=12,
                          tickvals=list(range(0, 301, 50))),
            hovertemplate="%{y}<br>%{x}:00<br>%{z:.0f} €/MWh<extra></extra>",
        ))
        fig.update_xaxes(side="top", dtick=6, tickangle=0, ticksuffix=":00", showgrid=False)
        fig.update_yaxes(autorange="reversed", showgrid=False, dtick=1)
        show_chart(fig, 760)
        st.caption("Each square is one hour, in Central European time. The number next to each country is its "
                   "average for the day.")

# 2. One country: the latest day, what wind and solar do to the price, and how it changed over the years
with tab_country:
    country = st.selectbox("Country", list(zones.values()), index=1)
    country_prices = prices[country].dropna()
    country_years = yearly[yearly["country"] == country].set_index("year").drop(columns="country")
    last_year = country_years.index.max()

    # Latest day with prices, compared with the 30 days before
    latest = country_prices.index[-1].date()
    today = country_prices[country_prices.index.date == latest]
    today = today.groupby(today.index.hour).mean()
    month = country_prices[(country_prices.index.date < latest) &
                           (country_prices.index.date >= latest - pd.Timedelta(days=30))]
    month = month.groupby(month.index.hour).mean()
    cheapest = [f"{hour}:00" for hour in sorted(today.nsmallest(3).index)]
    dearest = [f"{hour}:00" for hour in sorted(today.nlargest(3).index)]

    st.subheader(f"{country} on {latest.strftime('%d %B %Y')}")
    st.write(f"The average is {today.mean():.0f} €/MWh, against {month.mean():.0f} €/MWh in the 30 days before. "
             f"Cheapest hours: {', '.join(cheapest)}. Most expensive hours: {', '.join(dearest)}.")
    fig = go.Figure()
    fig.add_scatter(x=month.index, y=month, name="Average of the 30 days before", mode="lines",
                    line=dict(color=grey, width=2))
    fig.add_scatter(x=today.index, y=today, name=latest.strftime("%d %B"), mode="lines",
                    line=dict(color=blue, width=3, shape="hvh"))
    fig.update_xaxes(dtick=3, ticksuffix=":00", showgrid=False)
    fig.update_yaxes(title="€ per MWh", gridcolor="#eee", rangemode="tozero")
    fig.update_layout(hovermode="x unified")
    show_chart(fig, 340)
    st.caption("Wholesale prices in Central European time, before grid fees and taxes. 14:00 means from 14:00 to 15:00.")

    # One dot per day in the last 12 months: share of wind and solar against the average price
    # (only for the countries with enough data)
    zone = [code for code in zones if zones[code] == country][0]
    days = pd.DataFrame()
    if zone in solar_zones:
        energy = production[[zone + "_wind", zone + "_solar", zone + "_load"]].dropna().tail(24 * 365)
        energy = energy.groupby(energy.index.date).sum()
        days["share"] = (energy[zone + "_wind"] + energy[zone + "_solar"]) / energy[zone + "_load"] * 100
        days["price"] = country_prices.groupby(country_prices.index.date).mean()
        days = days.dropna().sort_values("share")

    if len(days) >= 300:
        st.subheader("Why some days are cheap")
        quarter = len(days) // 4
        st.write(f"In the quarter of days with the least wind and solar, power cost {days['price'].head(quarter).mean():.0f} €/MWh "
                 f"on average. In the quarter with the most, it cost {days['price'].tail(quarter).mean():.0f} €/MWh.")
        fig = go.Figure(go.Scatter(
            x=days["share"], y=days["price"], mode="markers", text=[day.strftime("%d %B %Y") for day in days.index],
            marker=dict(color=blue, size=7, opacity=0.5),
            hovertemplate="%{text}<br>Wind and solar: %{x:.0f}%<br>%{y:.0f} €/MWh<extra></extra>",
        ))
        fig.update_xaxes(title="Wind and solar, % of consumption", gridcolor="#eee", zeroline=False)
        fig.update_yaxes(title="Average price of the day, € per MWh", gridcolor="#eee")
        show_chart(fig, 420)
        st.caption("Each dot is one day of the last 12 months with data. Demand, gas prices and the neighbours also "
                   "move the price, so this is a link and not the full explanation.")

    # Average price by hour of the day, for the years the user picks
    st.subheader(f"The average day in {country}")
    chosen = st.multiselect("Years", list(country_years.index), default=[country_years.index.min(), 2023, last_year])
    fig = go.Figure()
    for year in sorted(chosen):
        year_prices = prices.loc[prices.index.year == year, country]
        by_hour = year_prices.groupby(year_prices.index.hour).mean()
        colour = grey
        if year == last_year:
            colour = blue
        elif year == 2022:
            colour = "#c94d2c"
        elif year > 2022:
            colour = "#7fb2e5"
        fig.add_scatter(x=by_hour.index, y=by_hour, name=str(year), mode="lines", line=dict(color=colour, width=3))
    fig.update_xaxes(dtick=3, ticksuffix=":00", showgrid=False)
    fig.update_yaxes(title="€ per MWh", gridcolor="#eee", rangemode="tozero")
    fig.update_layout(hovermode="x unified")
    show_chart(fig, 400)
    st.caption("Average price in each hour of the day, in Central European time.")

    st.subheader("Year by year")
    st.dataframe(country_years.rename(columns={
        "average_price": "Average price (€/MWh)",
        "negative_hours": "Hours below zero",
        "solar_capture_rate": "Solar capture rate (%)",
        "battery_margin": "Battery margin (thousand €/MW)",
    }))
    st.caption(f"{last_year} is the year so far, and its battery margin is at a yearly pace. "
               "Empty means there is no complete solar data. The definitions are in About the data.")

# 3. What changed: two years compared in every market
with tab_change:
    measures = {
        "Hours below zero": ["negative_hours", "Hours in the year"],
        "Average price": ["average_price", "€ per MWh"],
        "What solar earns": ["solar_capture_rate", "% of the average price"],
        "What a battery earns": ["battery_margin", "Thousand € per MW per year"],
        "Prices equal to the neighbour's": ["same_price", "% of the hours"],
    }
    measure = st.radio("Compare", list(measures), horizontal=True)
    col1, col2 = st.columns(2)
    first_year = col1.selectbox("From", years, index=1)
    last_year = col2.selectbox("To", years, index=0)
    column, unit = measures[measure]

    if first_year == last_year:
        st.info("Pick two different years.")
    elif column == "same_price":
        change_chart(borders.pivot(index="border", columns="year", values=column), first_year, last_year, unit)
        st.caption("Share of hours in which two neighbours were less than 1 €/MWh apart. When the cables between "
                   "them are full, the prices split.")
    else:
        change_chart(yearly.pivot(index="country", columns="year", values=column), first_year, last_year, unit)
        st.caption(f"{years[0]} is the year so far. Markets without data for both years are left out.")

# 4. Where the data comes from and what it can't tell
with tab_about:
    st.markdown("""
**Prices** are day-ahead prices from the ENTSO-E Transparency Platform. Tomorrow's prices come out in the early
afternoon and the app picks them up a little later.

**Hours below zero** counts hours whose average price is negative. Since October 2025 the market trades in
15-minute blocks, which I average into hours, so the latest counts are a bit low.

**Solar capture rate** is the average price solar plants receive, as a share of the normal average price.
Below 100% means solar sells when power is cheap. It leaves out subsidies and contracts.

**Battery margin** is for a 1 MW battery with 4 hours of storage that buys in the 4 cheapest hours of each day and
sells in the 4 most expensive, losing 15% of the energy. It ignores the order of the hours, grid fees, wear and the
cost of the battery, so read it as a ceiling and not as a business case.

**Market zones.** Italy, Denmark, Sweden and Norway have several, and I show one of each: Northern Italy, Western
Denmark, Stockholm and Oslo. Germany includes Luxembourg. Prices in local currency are left out: Poland before
20 November 2019, Romania before 18 June 2021 and Bulgaria before 22 January 2022.

Built by José Sá Nunes. The code is on [GitHub](https://github.com/josepaulonunes/european-electricity-tracker).
Personal project, views are my own.
""")
