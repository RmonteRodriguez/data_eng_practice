"""
Advisor scorecard: pick an advisor from the sidebar, see their book of
business benchmarked against the firm-wide average.
Run with: streamlit run app.py
"""
import sqlite3

import altair as alt
import pandas as pd
import streamlit as st

DB = "warehouse.db"

st.set_page_config(page_title="Advisor Scorecard", layout="wide")


@st.cache_data
def load_data():
    conn = sqlite3.connect(DB)
    fact = pd.read_sql("SELECT * FROM fact_transactions", conn, parse_dates=["txn_date"])
    clients = pd.read_sql("SELECT * FROM dim_clients", conn, parse_dates=["signup_date"])
    conn.close()
    return fact, clients


fact, clients = load_data()
n_advisors = clients["advisor_name"].nunique()

st.sidebar.title("Advisor Scorecard")
selected_advisor = st.sidebar.selectbox("Select advisor", sorted(clients["advisor_name"].unique()))

adv_fact = fact[fact["advisor_name"] == selected_advisor]
adv_clients = clients[clients["advisor_name"] == selected_advisor]

# firm-wide per-advisor benchmarks
firm_avg_clients = clients.groupby("advisor_name")["client_id"].nunique().mean()
firm_avg_txn_count = fact.groupby("advisor_name")["transaction_id"].count().mean()
firm_avg_net_flow = fact.groupby("advisor_name")["amount"].sum().mean()
firm_avg_deal_size = fact.groupby("advisor_name")["amount"].mean().mean()

# this advisor's KPIs
client_count = adv_clients["client_id"].nunique()
txn_count = len(adv_fact)
net_flow = adv_fact["amount"].sum()
avg_deal_size = adv_fact["amount"].mean() if txn_count else 0.0

st.title(f"Advisor Scorecard — {selected_advisor}")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Clients", client_count, delta=f"{client_count - firm_avg_clients:+.1f} vs firm avg")
col2.metric("Sales (Net Flow)", f"${net_flow:,.0f}", delta=f"{net_flow - firm_avg_net_flow:+,.0f} vs firm avg")
col3.metric("Volume (Txns)", txn_count, delta=f"{txn_count - firm_avg_txn_count:+.1f} vs firm avg")
col4.metric("Avg Deal Size", f"${avg_deal_size:,.0f}", delta=f"{avg_deal_size - firm_avg_deal_size:+,.0f} vs firm avg")

st.divider()

st.subheader("Monthly Net Flow Trend")
adv_monthly = (
    adv_fact.assign(month=adv_fact["txn_date"].dt.to_period("M").dt.to_timestamp())
    .groupby("month")["amount"].sum().rename("Net Flow").reset_index()
    .assign(Series=selected_advisor)
)
firm_monthly = (
    fact.assign(month=fact["txn_date"].dt.to_period("M").dt.to_timestamp())
    .groupby("month")["amount"].sum().div(n_advisors).rename("Net Flow").reset_index()
    .assign(Series="Firm Avg (per advisor)")
)
trend = pd.concat([adv_monthly, firm_monthly], ignore_index=True)

trend_chart = alt.Chart(trend).mark_line(point=True).encode(
    x=alt.X("month:T", title="Month"),
    y=alt.Y("Net Flow:Q", title="Net Flow ($)"),
    color=alt.Color("Series:N", title=None),
    tooltip=["month:T", "Series:N", alt.Tooltip("Net Flow:Q", format=",.0f")],
).properties(height=320)
st.altair_chart(trend_chart, width="stretch")

st.subheader("Activity Mix")
mix = adv_fact["txn_type"].value_counts().rename_axis("Type").reset_index(name="Count")
mix_chart = alt.Chart(mix).mark_bar().encode(
    x=alt.X("Count:Q"),
    y=alt.Y("Type:N", sort="-x", title=None),
    color=alt.Color("Type:N", legend=None),
    tooltip=["Type:N", "Count:Q"],
).properties(height=200)
st.altair_chart(mix_chart, width="stretch")

st.subheader("Data Quality")
adv_missing_email_rate = adv_clients["is_missing_email"].mean() if len(adv_clients) else 0.0
firm_missing_email_rate = clients["is_missing_email"].mean()
adv_missing_amount_rate = adv_fact["is_amount_missing"].mean() if len(adv_fact) else 0.0
firm_missing_amount_rate = fact["is_amount_missing"].mean()

dq1, dq2 = st.columns(2)
dq1.metric(
    "Clients Missing Email",
    f"{adv_missing_email_rate:.1%}",
    delta=f"{adv_missing_email_rate - firm_missing_email_rate:+.1%} vs firm avg",
    delta_color="inverse",
)
dq2.metric(
    "Txns Missing Amount",
    f"{adv_missing_amount_rate:.1%}",
    delta=f"{adv_missing_amount_rate - firm_missing_amount_rate:+.1%} vs firm avg",
    delta_color="inverse",
)

st.subheader("Client Roster")
per_client = adv_fact.groupby("client_id").agg(
    txn_count=("transaction_id", "count"), net_flow=("amount", "sum")
).reset_index()
roster = adv_clients[["client_id", "client_name", "state", "signup_date", "is_missing_email"]].merge(
    per_client, on="client_id", how="left"
)
roster["txn_count"] = roster["txn_count"].fillna(0).astype(int)
roster["net_flow"] = roster["net_flow"].fillna(0.0)
roster["is_missing_email"] = roster["is_missing_email"].map({1: "Yes", 0: "No"})
roster = roster.rename(columns={
    "client_id": "Client ID",
    "client_name": "Client",
    "state": "State",
    "signup_date": "Signup Date",
    "is_missing_email": "Missing Email",
    "txn_count": "Txn Count",
    "net_flow": "Net Flow",
})
st.dataframe(roster.sort_values("Net Flow", ascending=False), width="stretch", hide_index=True)
