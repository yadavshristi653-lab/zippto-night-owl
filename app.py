import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
BLUE, RED = "#12239E", "#D64550"


@st.cache_data
def load():
    return pd.read_csv("dashboard_data.csv.gz")


def metrics(d):
    per_customer = d.customer_id.value_counts()
    return {
        "Total Orders": len(d),
        "Total GMV": d.gmv.sum(),
        "AOV": d.gmv.mean(),
        "Margin per Order": d.contribution_margin.mean(),
        "Repeat Rate": (per_customer >= 2).mean() * 100,
        "On-time Rate": d.on_time.mean() * 100,
    }


def money(x):
    return f"-₹{abs(x):,.2f}" if x < 0 else f"₹{x:,.2f}"


df = load()
df = df[df.period == "Since launch"]

st.markdown(
    f"<div style='background:{BLUE};color:white;padding:16px;border-radius:8px;text-align:center'>"
    "<div style='font-size:28px;font-weight:700'>Zippto Night Owl: are late-night orders making or losing money?</div>"
    "<div>Delivered orders, since 28 Sep 2026</div></div>",
    unsafe_allow_html=True,
)

# Filters: an empty box means "all"
c1, c2, c3, c4 = st.columns(4)
filters = {
    "city": c1.multiselect("City", sorted(df.city.unique())),
    "week_start": c2.multiselect("Week", sorted(df.week_start.unique())),
    "experiment_group": c3.multiselect("Experiment Group", sorted(df.experiment_group.dropna().unique())),
}
band = c4.radio("Hour Band", ["All", "Day", "Night"], horizontal=True)
for column, chosen in filters.items():
    if chosen:
        df = df[df[column].isin(chosen)]
if band != "All":
    df = df[df.hour_band == band]

if df.empty:
    st.warning("No orders match these filters.")
    st.stop()

# KPI cards
m = metrics(df)
values = [f"{m['Total Orders']:,}", f"₹{m['Total GMV'] / 1e7:.2f} Cr", money(m["AOV"]),
          money(m["Margin per Order"]), f"{m['Repeat Rate']:.2f}%", f"{m['On-time Rate']:.2f}%"]
for col, label, value in zip(st.columns(6), m, values):
    col.metric(label, value, border=True)

# Drill-down: city -> store -> hour
st.subheader("Drill-down: City → Store → Hour")
a, b = st.columns(2)
city = a.selectbox("Open a city", ["All cities"] + sorted(df.city.unique()))
view, level = df, "city"
if city != "All cities":
    view, level = df[df.city == city], "store_id"
    store = b.selectbox("Open a store", ["All stores"] + sorted(view.store_id.unique().tolist()))
    if store != "All stores":
        view, level = view[view.store_id == store], "hour"

table = pd.DataFrame([{level: key, **metrics(group)} for key, group in view.groupby(level)])
table = table.rename(columns={"city": "City", "store_id": "Store", "hour": "Hour"})
st.dataframe(
    table.style.format({"Total Orders": "{:,}", "Total GMV": "₹{:,.0f}", "AOV": money,
                        "Margin per Order": money, "Repeat Rate": "{:.2f}%", "On-time Rate": "{:.2f}%"}),
    hide_index=True, width="stretch",
)

# Margin by hour
st.subheader("Margin per Order by Hour")
hourly = view.groupby("hour", as_index=False).contribution_margin.mean()
hourly["Hour"] = hourly.hour.map(lambda h: f"{h:02d}:00")
base = alt.Chart(hourly).encode(
    x=alt.X("Hour:N", sort=None, axis=alt.Axis(labelAngle=-90)),
    y=alt.Y("contribution_margin:Q", title="Margin per order (₹)"),
)
bars = base.mark_bar().encode(
    color=alt.condition("datum.contribution_margin < 0", alt.value(RED), alt.value(BLUE)),
    tooltip=["Hour", alt.Tooltip("contribution_margin:Q", format=".2f", title="Margin ₹")],
)
labels = base.mark_text(dy=-8, fontSize=12).encode(text=alt.Text("contribution_margin:Q", format=".0f"))
zero = alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="gray").encode(y="y:Q")
st.altair_chart(bars + zero + labels, width="stretch")

from chat import ask_the_data
ask_the_data(load())
