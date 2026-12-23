import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

blue = "#0066cc"
grey = "#9aa3ad"
yearly = pd.read_csv("data/yearly.csv")
borders = pd.read_csv("data/borders.csv")


# No box around the chart, only a light grid
def clean_chart(ax):
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    ax.set_axisbelow(True)


# Two dots per row, one for each year, joined by a line
def change_chart(table, first_year, last_year, xlabel, file):
    table = table[[first_year, last_year]].dropna().sort_values(last_year)
    fig, ax = plt.subplots(figsize=(9, 1.2 + 0.27 * len(table)))
    ax.hlines(table.index, table[first_year], table[last_year], color="#d5d9de", linewidth=3)
    ax.scatter(table[first_year], table.index, color=grey, s=40, label=str(first_year), zorder=3)
    ax.scatter(table[last_year], table.index, color=blue, s=60, label=str(last_year), zorder=3)
    clean_chart(ax)
    ax.grid(True, axis="x", color="#eeeeee")
    ax.margins(y=0.02)
    ax.set_xlabel(xlabel)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig("figures/" + file, dpi=150)
    plt.close(fig)


# 1. Hours with a negative price in each country, 2025 and 2026
negative = yearly.pivot(index="country", columns="year", values="negative_hours")
change_chart(negative, 2025, 2026, "Hours with a negative price", "negative_hours.png")

# 2. Neighbours with the same price, 2019 and 2026
same_price = borders.pivot(index="border", columns="year", values="same_price")
change_chart(same_price, 2019, 2026, "% of hours less than 1 €/MWh apart", "same_price.png")

# 3. Solar capture rate since 2019: every country in grey, and three examples in colour
capture = yearly.pivot(index="year", columns="country", values="solar_capture_rate").dropna(axis=1, how="all")
examples = {"Italy (North)": "#c94d2c", "Spain": "#b87f00", "Germany": blue}
label_height = {"Italy (North)": 81, "Spain": 54.5, "Germany": 50.5}

fig, ax = plt.subplots(figsize=(9, 5))
ax.plot(capture.index, capture, color="#d5d9de", linewidth=1.5)
for country in examples:
    ax.plot(capture.index, capture[country], color=examples[country], linewidth=3)
    ax.text(capture.index[-1] + 0.1, label_height[country], country, color=examples[country], va="center")
ax.axhline(100, color="#333333", linewidth=1, linestyle=":")
clean_chart(ax)
ax.grid(True, axis="y", color="#eeeeee")
ax.set_ylim(40, 115)
ax.set_xlim(2018.9, 2027.3)
ax.set_xticks(capture.index)
ax.set_ylabel("Price earned by solar, % of the average price")
fig.tight_layout()
fig.savefig("figures/solar_capture.png", dpi=150)
plt.close(fig)

# 4. Card for the front page of my site: every market on 5 April 2026, in the colours of the app
price_colours = ["#3f7cc4", "#fdf4d3", "#fbdd8f", "#f6b354", "#e67f3c", "#c94d2c", "#972820", "#5a1014"]
prices = pd.read_csv("data/europe_prices.csv", index_col="time_utc")
prices.index = pd.to_datetime(prices.index, utc=True).tz_convert("Europe/Brussels")
day = prices[prices.index.strftime("%Y-%m-%d") == "2026-04-05"].dropna(axis=1)

fig, ax = plt.subplots(figsize=(6, 5))
ax.pcolormesh(day.T.values, cmap=ListedColormap(price_colours), vmin=-50, vmax=350, edgecolors="white", linewidth=0.8)
ax.invert_yaxis()
clean_chart(ax)
ax.spines["bottom"].set_visible(False)
ax.set_yticks([])
ax.set_xticks([0.5, 6.5, 12.5, 18.5], ["0:00", "6:00", "12:00", "18:00"], fontsize=13)
ax.set_title("One day in 26 power markets\nBlue means a price below zero", fontsize=15, loc="left")
fig.tight_layout()
fig.savefig("figures/card.png", dpi=150)
print("Saved 4 charts in figures/")
