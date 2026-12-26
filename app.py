# Zippto Night Owl dashboard
# Run with:  streamlit run app.py
# The notebook did the cleaning and saved the tidy CSV files this app reads.

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
# Chart background formatting
plt.rcParams.update({
    "figure.facecolor": "#080B0F",
    "axes.facecolor": "#080B0F",
    "axes.edgecolor": "#444444",
    "axes.labelcolor": "#FFFFFF",
    "text.color": "#FFFFFF",
    "xtick.color": "#FFFFFF",
    "ytick.color": "#FFFFFF",
    "grid.color": "#444444",
    "legend.facecolor": "#080B0F",
    "legend.edgecolor": "#444444"
})

NIGHT = "#159E8B"   # Night = Teal
DAY = "#64748B"     # Day = Slate Grey
LOSS = "#E05252"    # Loss = Red
# ------------------------------------------------------------------
# 1. Load the data (cache = read the files once, not on every click)
# ------------------------------------------------------------------
@st.cache_data
def load_files():
    orders = pd.read_csv("dashboard_orders.csv", parse_dates=["date", "week"])
    orders["week_text"] = orders["week"].dt.strftime("%Y-%m-%d")
    users = pd.read_csv("dashboard_users.csv")
    answers = pd.read_csv("answer_table.csv")
    return orders, users, answers


try:
    orders, users, answers = load_files()
except FileNotFoundError:
    st.error("Data files not found. Run the notebook first and keep the CSV files next to app.py.")
    st.stop()

# ------------------------------------------------------------------
# 2. Title and sidebar filters
# ------------------------------------------------------------------
st.title("Zippto Night Owl")
st.write("Are late-night orders (00:00 to 04:00 IST) making or losing money?")

st.sidebar.header("Filters")
all_cities = sorted(orders["city"].unique())
cities = st.sidebar.multiselect("City", all_cities, default=all_cities)

band_order = ["Night 00-04", "Morning 06-11", "Midday 11-16", "Evening 16-21", "Late 21-24"]
bands = st.sidebar.multiselect("Hour band", band_order, default=band_order)

all_weeks = sorted(orders["week_text"].unique())
launch_week = orders[orders["post_launch"] == True]["week_text"].min()
start_week, end_week = st.sidebar.select_slider("Weeks (starting Monday)", options=all_weeks,
                                                value=(launch_week, all_weeks[-1]))

groups = st.sidebar.multiselect("Experiment group", ["free_delivery", "control"],
                                default=["free_delivery", "control"])

# apply the filters one by one
f = orders[orders["city"].isin(cities)]
f = f[f["hour_band"].isin(bands)]
f = f[f["experiment_group"].isin(groups)]
f = f[(f["week_text"] >= start_week) & (f["week_text"] <= end_week)]

if len(f) == 0:
    st.warning("No orders match these filters. Select more cities, bands or weeks.")
    st.stop()

night = f[f["band"] == "Night"]

# ------------------------------------------------------------------
# 3. KPI cards
# ------------------------------------------------------------------
orders_per_customer = f.groupby("customer_id").size()
repeat_rate = (orders_per_customer >= 2).mean() * 100         # customers with 2+ orders

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Orders", f"{len(f):,}")
c2.metric("GMV", f"Rs {f['gmv'].sum() / 1000000:.1f} M")
c3.metric("AOV", f"Rs {f['gmv'].mean():.0f}")
c4.metric("Margin / order", f"Rs {f['margin'].mean():.2f}")
c5.metric("Repeat rate", f"{repeat_rate:.1f}%", help="Customers with 2 or more orders in this selection")
c6.metric("On-time", f"{f['on_time'].mean() * 100:.1f}%", help="Night promise 15 min, day promise 10 min")

# ------------------------------------------------------------------
# 4. Tabs
# ------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Unit economics", "Stores", "Experiment", "Answers and insights"])

# ---------------- Overview ----------------
with tab1:
    left, right = st.columns(2)

    with left:
        st.subheader("Orders per week")
        weekly = f.groupby(["week", "band"]).size().unstack(fill_value=0)
        fig, ax = plt.subplots(figsize=(6, 3.5))
        weekly.plot(ax=ax, color={"Day": DAY, "Night": NIGHT}, marker="o")
        ax.set_ylim(0, weekly.max().max() * 1.2)
        ax.set_xlabel("")
        st.pyplot(fig)

    with right:
        st.subheader("Orders by hour")
        fig, ax = plt.subplots(figsize=(6, 3.5))
        f.groupby("hour").size().plot(kind="bar", ax=ax, color=NIGHT)
        ax.set_xlabel("hour of day (IST)")
        st.pyplot(fig)

    st.subheader("City summary")
    city_table = f.groupby("city").agg(orders=("customer_id", "count"),
                                       net_gmv=("net_gmv", "sum"),
                                       aov=("gmv", "mean"),
                                       margin_per_order=("margin", "mean"),
                                       on_time=("on_time", "mean"))
    city_table["on_time"] = city_table["on_time"] * 100
    st.dataframe(city_table.sort_values("net_gmv", ascending=False).round(2))

# ---------------- Unit economics ----------------
with tab2:
    st.subheader("Where does the money go? (average per order, Rs)")
    unit = f.groupby("band")[["gmv", "discount", "net_revenue", "rider_cost", "packaging", "store_cost", "margin"]].mean().T
    unit.index = ["GMV", "Discount", "Net revenue", "Rider cost", "Packaging", "Store cost", "Margin"]

    left, right = st.columns(2)
    with left:
        st.dataframe(unit.round(2))
        st.caption("Net revenue = 22% of (GMV - discount) + delivery fee. "
                   "Margin = net revenue - rider cost - packaging - store cost.")
    with right:
        by_band = f.groupby("hour_band")["margin"].mean().reindex(band_order).dropna()
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.bar(by_band.index, by_band.values, color=np.where(by_band.values < 0, LOSS, NIGHT))
        ax.axhline(0, color="black", linewidth=0.8)
        ax.set_title("Margin per order by hour band (Rs)")
        ax.tick_params(axis="x", rotation=30)
        st.pyplot(fig)

    if len(night) > 0:
        st.subheader("Do night stores break even?")
        store_cost_per_night = 2300                       # from the cost sheet
        profit_before_store = night["profit_before_store"].mean()
        store_nights = night.groupby(["store_id", "date"]).ngroups

        b1, b2, b3 = st.columns(3)
        b1.metric("Profit per night order (before store cost)", f"Rs {profit_before_store:.2f}")
        b2.metric("Orders needed per store per night", f"{store_cost_per_night / profit_before_store:.1f}")
        b3.metric("Orders each store actually gets", f"{len(night) / store_nights:.1f}")

# ---------------- Stores ----------------
with tab3:
    city_choice = st.selectbox("Pick a city", cities)
    city_data = f[f["city"] == city_choice]

    store_table = city_data.groupby("store_id").agg(orders=("customer_id", "count"),
                                                    margin_per_order=("margin", "mean"),
                                                    on_time=("on_time", "mean"))
    store_table["on_time"] = store_table["on_time"] * 100
    st.dataframe(store_table.sort_values("margin_per_order").round(2))

    store_choice = st.selectbox("Pick a store", store_table.index)
    store_data = city_data[city_data["store_id"] == store_choice]
    st.write("**Orders by hour at this store**")
    st.bar_chart(store_data.groupby("hour").size(), color=NIGHT)

# ---------------- Experiment ----------------
with tab4:
    st.subheader("Did free night delivery help?")
    st.caption("Per assigned user, including users who never ordered at night. "
               "Uses the City filter and the 8 weeks since launch. Other filters do not apply here.")

    users_in_city = users[users["city"].isin(cities)]
    since = orders[(orders["post_launch"] == True) & (orders["customer_id"].isin(users_in_city["customer_id"]))]
    night_since = since[since["band"] == "Night"]

    # one row per user
    u = users_in_city[["customer_id", "experiment_group"]].copy()
    u = u.merge(night_since.groupby("customer_id").size().reset_index(name="night_orders"), on="customer_id", how="left")
    u = u.merge(since.groupby("customer_id")["profit_before_store"].sum().reset_index(name="total_profit"), on="customer_id", how="left")
    u = u.fillna(0)
    u["converted"] = (u["night_orders"] > 0).astype(int)

    free = u[u["experiment_group"] == "free_delivery"]
    control = u[u["experiment_group"] == "control"]

    compare = pd.DataFrame({"free_delivery": free[["night_orders", "converted", "total_profit"]].mean(),
                            "control": control[["night_orders", "converted", "total_profit"]].mean()})
    compare["difference"] = compare["free_delivery"] - compare["control"]
    compare["change_%"] = compare["difference"] / compare["control"] * 100

    # z-score for night orders: above 2 means the difference is probably not luck
    std_error = (free["night_orders"].var() / len(free) + control["night_orders"].var() / len(control)) ** 0.5
    z_score = compare.loc["night_orders", "difference"] / std_error

    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Free-delivery users", f"{len(free):,}")
    e2.metric("Control users", f"{len(control):,}")
    e3.metric("Night orders per user", f"{compare.loc['night_orders', 'free_delivery']:.3f}",
              delta=f"{compare.loc['night_orders', 'change_%']:+.1f}% vs control")
    e4.metric("Profit per user (all orders)", f"Rs {compare.loc['total_profit', 'difference']:+.2f}",
              help="Free minus control. Negative = free delivery lost money per user.")

    st.dataframe(compare.round(3))
    st.caption(f"z-score for night orders = {z_score:.1f} (above 2 means the lift is probably real). "
               "Profit is before the fixed store cost, which is the same for both groups.")

    # lift for each week: does it fade?
    st.subheader("Does the effect fade? Lift by week")
    weekly_orders = night_since.groupby(["week", "experiment_group"]).size().unstack()
    users_per_group = u["experiment_group"].value_counts()
    per_user = weekly_orders / users_per_group                       # night orders per user each week
    weekly_lift = (per_user["free_delivery"] / per_user["control"] - 1) * 100

    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.plot(weekly_lift.index.strftime("%d %b"), weekly_lift.values, marker="o", color=NIGHT)
    ax.axhline(0, color=LOSS)
    ax.set_ylabel("lift in night orders per user (%)")
    ax.set_xlabel("week starting")
    st.pyplot(fig)
    st.caption("A lift that falls towards the red zero line is a novelty effect: it fades over time.")

# ---------------- Answers and insights ----------------
with tab5:
    st.subheader("Answers to the 12 questions")
    st.caption("Calculated in the notebook. They do not change with the filters.")
    st.dataframe(answers[["#", "question", "answer"]], hide_index=True)

    # numbers for the whole period since launch
    since_all = orders[orders["post_launch"] == True]
    night_all = since_all[since_all["band"] == "Night"]
    day_all = since_all[since_all["band"] == "Day"]
    city_margin = night_all.groupby("city")["margin"].mean().sort_values()

    st.subheader("What the data says")
    st.write(f"1. Night orders lose money: **Rs {night_all['margin'].mean():.2f}** per order at night "
             f"against **Rs {day_all['margin'].mean():.2f}** by day.")
    st.write(f"2. Weakest city at night: **{city_margin.index[0]}** (Rs {city_margin.iloc[0]:.2f} per order). "
             f"Best: **{city_margin.index[-1]}** (Rs {city_margin.iloc[-1]:.2f}).")
    st.write("3. The cause is quiet stores, not bad orders: a night order earns money before the fixed store cost.")
    st.write("4. Free delivery gave a short boost that fades, and it lowers profit per user.")

    st.subheader("Recommendation")
    st.write("- Do not scale night delivery as it runs today, and do not roll out free delivery.")
    st.write("- Pause night delivery in Gurugram and Hyderabad.")
    st.write("- In Bengaluru and Mumbai, test 2 night stores instead of 4 for 4 weeks.")
