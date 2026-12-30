'''
# Project Name : Delivery Delay Control Tower
# Use Case     : 5 – Delivery Delay Control Tower
# Company      : Crevavi Technologies
# Author       : Mugdha Sunil Baviskar
# Date         : 23-11-2026
# Technologies : Python, Streamlit, Pandas, NumPy, Matplotlib, CSV
# Description  : Monitors shipment delays and analyzes delivery performance across carriers, regions, and routes. Identifies delay causes, severity, and associated costs to support operational decisions.
'''
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Delivery Delay Control Tower", page_icon="🚚", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("data/consignments.csv")
    for c in ["shipment_date", "expected_delivery_date", "actual_delivery_date"]:
        df[c] = pd.to_datetime(df[c])
    return df

df = load_data()

# ---------- THEME ----------
st.markdown("""
<style>
.stApp {background:#f4f6fa;color:#17243a;}
header[data-testid="stHeader"] {background:transparent;}
[data-testid="stDecoration"] {display:none;}
.block-container {padding-top:1.5rem;padding-bottom:1rem;}
[data-testid="stSidebar"] {background:#17243a;}
[data-testid="stSidebar"] * {color:#fff !important;}
[data-testid="stSidebar"] [data-testid="stMetric"] {
    background:#243650;border:1px solid #3a506d;border-radius:9px;padding:12px;
}
[data-testid="stSidebar"] [data-testid="stMetricLabel"] {color:#d4deeb !important;}
[data-testid="stSidebar"] [data-testid="stMetricValue"] {color:#fff !important;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#c4d0df !important;}
.main-title {font-size:27px;font-weight:750;color:#17243a;margin-bottom:2px;}
.sub-title {font-size:14px;color:#64748b;margin-bottom:18px;}
h1,h2,h3,h4,p,label,.stMarkdown {color:#26364d;}
div[data-testid="stMetric"] {
    background:#fff;border:1px solid #e2e8f0;border-radius:9px;padding:12px;
}
div[data-testid="stMetricLabel"] {color:#64748b !important;}
div[data-testid="stMetricValue"] {color:#17243a !important;}
.stSelectbox label,.stMultiSelect label,.stDateInput label {color:#26364d !important;}
[data-testid="stExpander"] {background:#fff;border:1px solid #e2e8f0;border-radius:8px;}
.stAlert p {color:#17243a !important;}
[data-testid="stTable"] {background:#fff;border:1px solid #e2e8f0;border-radius:8px;}
</style>
""", unsafe_allow_html=True)

# ---------- CHART HELPERS ----------
def style_chart(ax, title, ylabel=None):
    ax.set_title(title, fontsize=10, fontweight="bold", color="#17243a", pad=9)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=8, color="#475569")
    ax.tick_params(axis="both", labelsize=8, colors="#475569")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#d9e1eb")
    ax.spines["bottom"].set_color("#d9e1eb")
    ax.grid(axis="y", alpha=.18)
    ax.set_axisbelow(True)

def show_chart(fig):
    fig.tight_layout()
    st.pyplot(fig, use_container_width=True)
    plt.close(fig)

def observation(title, message):
    st.markdown(f"""
    <div style="background:#eaf1f8;border-left:4px solid #3977b8;
    padding:12px 15px;border-radius:7px;margin:7px 0;color:#17243a;">
    <b>{title}</b><br>{message}
    </div>
    """, unsafe_allow_html=True)

# ---------- SIDEBAR ----------
st.sidebar.title("🚚 Delivery Control")
st.sidebar.caption("Shipment monitoring and delay intelligence")
st.sidebar.divider()

page = st.sidebar.radio("Navigation", [
    "Executive Overview", "Carrier Performance",
    "Region & Route Analysis", "Delivery Trends",
    "Delay Severity & Cost", "Root Cause Analysis"
])

st.sidebar.divider()
st.sidebar.metric("Total Shipments", f"{len(df):,}")
st.sidebar.metric("Late Deliveries", f"{(df['delivery_status'] == 'Late').sum():,}")

# ---------- HEADER ----------
st.markdown('<div class="main-title">Delivery-Delay Control Tower</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Monitor delivery performance, identify delay drivers and understand operational impact.</div>', unsafe_allow_html=True)

# ---------- FILTERS ----------
with st.expander("⚙️ Shipment Filters", expanded=False):
    c1, c2, c3 = st.columns(3)
    with c1:
        carriers = st.multiselect("Carrier", sorted(df["carrier"].unique()), default=sorted(df["carrier"].unique()))
    with c2:
        regions = st.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
    with c3:
        dates = st.date_input("Shipment Date Range", value=(df["shipment_date"].min().date(), df["shipment_date"].max().date()))

if len(dates) != 2:
    st.warning("Please select both a start date and an end date.")
    st.stop()

data = df[
    df["carrier"].isin(carriers) & df["region"].isin(regions) &
    (df["shipment_date"].dt.date >= dates[0]) &
    (df["shipment_date"].dt.date <= dates[1])
].copy()

if data.empty:
    st.warning("No shipments match the selected filters.")
    st.stop()

total = len(data)
late = data[data["delivery_status"] == "Late"]
on_time = total - len(late)
late_rate = len(late) / total * 100
on_time_rate = 100 - late_rate
avg_delay = late["delay_days"].mean() if len(late) else 0
delay_cost = data["delay_cost"].sum()


# ---------- EXECUTIVE OVERVIEW ----------
if page == "Executive Overview":

    st.subheader("Executive Summary")
    st.caption("A consolidated view of shipment performance, delivery delays and financial impact.")

    # KPI CARDS
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Shipments", f"{total:,}")
    c2.metric("On-Time Deliveries", f"{on_time_rate:.1f}%")
    c3.metric("Late Deliveries", f"{len(late):,}")
    c3.caption(f"🔴 {late_rate:.1f}% of shipments")
    c4.metric("Average Delay", f"{avg_delay:.1f} days")

    st.divider()

    # DELIVERY STATUS
    st.markdown("### Delivery Status")
    st.caption("Overall split between successfully delivered and delayed shipments.")

    st.markdown(f"""
    <div style="background:#ffffff;padding:18px 20px;border:1px solid #e2e8f0;
    border-radius:10px;margin-bottom:10px;">
        <div style="display:flex;justify-content:space-between;gap:15px;
        flex-wrap:wrap;margin-bottom:12px;">
            <div style="color:#137c68;font-weight:600;">
                ● On Time &nbsp; {on_time:,} shipments ({on_time_rate:.1f}%)
            </div>
            <div style="color:#c45d43;font-weight:600;">
                ● Late &nbsp; {len(late):,} shipments ({late_rate:.1f}%)
            </div>
        </div>
        <div style="height:16px;display:flex;background:#e76f51;
        border-radius:8px;overflow:hidden;">
            <div style="width:{on_time_rate:.2f}%;background:#16a085;"></div>
        </div>
        <div style="display:flex;justify-content:space-between;
        margin-top:9px;color:#64748b;font-size:12px;">
            <span>On-time performance</span>
            <span>Late delivery percentage: {late_rate:.1f}%</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # PERFORMANCE ANALYSIS
    st.markdown("### Delivery Performance Analysis")

    carrier_summary = data.groupby("carrier").agg(
        Shipments=("shipment_id", "count"),
        Late=("delivery_status", lambda x: (x == "Late").sum())
    )
    carrier_summary["Late Rate"] = carrier_summary["Late"] / carrier_summary["Shipments"] * 100
    carrier_summary = carrier_summary.sort_values("Late Rate")

    region_summary = data.groupby("region").agg(
        Shipments=("shipment_id", "count"),
        Late=("delivery_status", lambda x: (x == "Late").sum())
    )
    region_summary["Late Rate"] = region_summary["Late"] / region_summary["Shipments"] * 100
    region_summary = region_summary.sort_values("Late Rate")

    left, right = st.columns(2)

    with left:
        st.markdown("**Carrier-wise late delivery rate**")
        fig, ax = plt.subplots(figsize=(5, 3.2))
        bars = ax.barh(carrier_summary.index, carrier_summary["Late Rate"],
                       color="#3977b8", height=.55)
        ax.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=8)
        style_chart(ax, "", "Late delivery (%)")
        ax.set_xlim(0, max(carrier_summary["Late Rate"].max() * 1.25, 1))
        show_chart(fig)

    with right:
        st.markdown("**Region-wise late delivery rate**")
        fig, ax = plt.subplots(figsize=(5, 3.2))
        bars = ax.barh(region_summary.index, region_summary["Late Rate"],
                       color="#d97757", height=.55)
        ax.bar_label(bars, fmt="%.1f%%", padding=4, fontsize=8)
        style_chart(ax, "", "Late delivery (%)")
        ax.set_xlim(0, max(region_summary["Late Rate"].max() * 1.25, 1))
        show_chart(fig)

    st.divider()

    # FINANCIAL IMPACT
    st.markdown("### Financial Overview")
    f1, f2, f3 = st.columns(3)
    f1.metric("Total Freight Expenditure", f"₹{data['freight_cost'].sum():,.0f}")
    f2.metric("Estimated Delay Cost", f"₹{delay_cost:,.0f}")
    f3.metric(
        "Average Cost per Late Shipment",
        f"₹{late['delay_cost'].mean():,.0f}" if len(late) else "₹0"
    )

    st.divider()

    # KEY OPERATIONAL FINDINGS
    st.markdown("### Key Operational Findings")

    worst_carrier = carrier_summary["Late Rate"].idxmax()
    best_carrier = carrier_summary["Late Rate"].idxmin()
    worst_region = region_summary["Late Rate"].idxmax()
    worst_cause = late["delay_cause"].value_counts().idxmax() if len(late) else "None"

    x1, x2 = st.columns(2)

    with x1:
        observation(
            "Carrier Requiring Attention",
            f"{worst_carrier} records the highest late-delivery rate "
            f"({carrier_summary.loc[worst_carrier, 'Late Rate']:.1f}%)."
        )
        observation(
            "Best Performing Carrier",
            f"{best_carrier} has the lowest late-delivery rate "
            f"({carrier_summary.loc[best_carrier, 'Late Rate']:.1f}%)."
        )

    with x2:
        observation(
            "Regional Risk",
            f"{worst_region} has the highest regional late-delivery rate "
            f"({region_summary.loc[worst_region, 'Late Rate']:.1f}%)."
        )
        observation(
            "Most Frequent Delay Cause",
            f"{worst_cause} is the most frequently reported cause "
            f"among delayed shipments."
        )


# ---------- CARRIER PERFORMANCE ----------
elif page == "Carrier Performance":
    st.subheader("Carrier-Level Performance")

    summary = data.groupby("carrier").agg(
        Shipments=("shipment_id", "count"),
        Late_Shipments=("delivery_status", lambda x: (x == "Late").sum()),
        Average_Distance=("distance_km", "mean"),
        Average_Freight=("freight_cost", "mean"),
        Delay_Cost=("delay_cost", "sum")
    )
    summary["Late Rate"] = summary["Late_Shipments"] / summary["Shipments"] * 100
    summary = summary.sort_values("Late Rate")

    left, right = st.columns(2)
    with left:
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.barh(summary.index, summary["Late Rate"], color="#e76f51", height=.55)
        style_chart(ax, "Late Delivery Rate", "Late delivery (%)")
        show_chart(fig)

    with right:
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.bar(summary.index, summary["Shipments"], color="#3977b8", width=.6)
        style_chart(ax, "Shipment Volume", "Shipments")
        ax.tick_params(axis="x", rotation=20)
        show_chart(fig)

    st.subheader("Carrier Performance Details")
    st.table(summary.round(2).rename_axis("Carrier").reset_index())

    best, worst = summary["Late Rate"].idxmin(), summary["Late Rate"].idxmax()
    observation("Best Performing Carrier", f"{best} has the lowest late-delivery rate ({summary.loc[best, 'Late Rate']:.1f}%).")
    observation("Carrier Requiring Attention", f"{worst} has the highest late-delivery rate ({summary.loc[worst, 'Late Rate']:.1f}%).")

# ---------- REGION AND ROUTE ANALYSIS ----------
elif page == "Region & Route Analysis":
    st.subheader("Regional Delivery Performance")

    region_summary = data.groupby("region").agg(
        Shipments=("shipment_id", "count"),
        Late=("delivery_status", lambda x: (x == "Late").sum())
    )
    region_summary["Late Rate"] = region_summary["Late"] / region_summary["Shipments"] * 100
    region_summary = region_summary.sort_values("Late Rate")

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.barh(region_summary.index, region_summary["Late Rate"], color="#d97757", height=.55)
    style_chart(ax, "Late Delivery Rate by Region", "Late delivery (%)")
    show_chart(fig)

    st.subheader("Route Analysis")
    route_summary = data.groupby("route").agg(
        Shipments=("shipment_id", "count"),
        Late=("delivery_status", lambda x: (x == "Late").sum()),
        Average_Delay=("delay_days", "mean")
    )
    route_summary["Late Rate"] = route_summary["Late"] / route_summary["Shipments"] * 100
    top_routes = route_summary.sort_values("Late Rate", ascending=False).head(10)

    left, right = st.columns([1.1, 1])
    with left:
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.barh(top_routes.index[::-1], top_routes["Late Rate"][::-1], color="#3977b8", height=.55)
        style_chart(ax, "Top 10 Routes by Late Rate", "Late delivery (%)")
        show_chart(fig)
    with right:
        st.table(top_routes.round(2).rename_axis("Route").reset_index())

# ---------- DELIVERY TRENDS ----------
elif page == "Delivery Trends":
    st.subheader("Daily and Weekly Delivery Trends")

    daily = data.set_index("shipment_date").resample("D").agg(
        Total=("shipment_id", "count"),
        Late=("delivery_status", lambda x: (x == "Late").sum())
    )
    daily["Late Rate"] = np.where(daily["Total"] > 0, daily["Late"] / daily["Total"] * 100, np.nan)

    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(daily.index, daily["Late Rate"], color="#e76f51", linewidth=1.5)
    ax.axhline(18, linestyle="--", color="#64748b", linewidth=1, label="18% reference")
    style_chart(ax, "Daily Late Delivery Trend", "Late delivery (%)")
    ax.legend(fontsize=8)
    fig.autofmt_xdate()
    show_chart(fig)

    weekly = data.set_index("shipment_date").resample("W").agg(
        Total=("shipment_id", "count"),
        Late=("delivery_status", lambda x: (x == "Late").sum())
    )
    weekly["Late Rate"] = weekly["Late"] / weekly["Total"] * 100

    fig, ax = plt.subplots(figsize=(9, 2.8))
    ax.bar(weekly.index.strftime("%d %b"), weekly["Late Rate"], color="#3977b8", width=.6)
    style_chart(ax, "Weekly Late Delivery Rate", "Late delivery (%)")
    ax.tick_params(axis="x", rotation=20)
    show_chart(fig)
    st.caption("The dashed line represents an 18% late-delivery reference.")

# ---------- DELAY SEVERITY AND COST ----------
elif page == "Delay Severity & Cost":
    st.subheader("Delay Severity Distribution")
    order = ["On Time", "Minor", "Moderate", "Severe"]
    counts = data["delay_severity"].value_counts().reindex(order, fill_value=0)

    left, right = st.columns(2)
    with left:
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.bar(counts.index, counts.values, color=["#16a085", "#e9c46a", "#f4a261", "#e76f51"], width=.6)
        style_chart(ax, "Shipments by Delay Severity", "Shipments")
        show_chart(fig)

    with right:
        fig, ax = plt.subplots(figsize=(5, 3))
        if len(late):
            late["delay_days"].hist(bins=8, ax=ax, edgecolor="white", color="#3977b8")
        style_chart(ax, "Distribution of Delay Days", "Shipments")
        ax.set_xlabel("Delay days", fontsize=8)
        show_chart(fig)

    st.subheader("Financial Impact by Severity")
    costs = data.groupby("delay_severity")["delay_cost"].sum().reindex(order, fill_value=0)
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.bar(costs.index, costs.values, color="#d97757", width=.6)
    style_chart(ax, "Delay Cost by Severity", "Estimated cost (₹)")
    show_chart(fig)

    a, b = st.columns(2)
    a.metric("Total Estimated Delay Cost", f"₹{delay_cost:,.0f}")
    b.metric("Average Cost per Late Shipment", f"₹{late['delay_cost'].mean():,.0f}" if len(late) else "₹0")

# ---------- ROOT CAUSE ANALYSIS ----------
elif page == "Root Cause Analysis":
    st.subheader("Identifying the Main Causes of Delay")

    if late.empty:
        st.info("No late deliveries are present in the selected filters.")
    else:
        causes = late.groupby("delay_cause").agg(
            Delayed_Shipments=("shipment_id", "count"),
            Average_Delay=("delay_days", "mean"),
            Delay_Cost=("delay_cost", "sum")
        ).sort_values("Delayed_Shipments", ascending=False)

        left, right = st.columns(2)
        with left:
            fig, ax = plt.subplots(figsize=(5, 3))
            ax.barh(causes.index[::-1], causes["Delayed_Shipments"][::-1], color="#e76f51", height=.55)
            style_chart(ax, "Delayed Shipments by Cause", "Shipments")
            show_chart(fig)

        with right:
            fig, ax = plt.subplots(figsize=(5, 3))
            ax.bar(causes.index, causes["Average_Delay"], color="#3977b8", width=.6)
            style_chart(ax, "Average Delay by Cause", "Average days")
            ax.tick_params(axis="x", rotation=30)
            show_chart(fig)

        st.subheader("Root Cause Impact")
        st.table(causes.round(2).rename_axis("Delay Cause").reset_index())

        main_cause = causes["Delayed_Shipments"].idxmax()
        main_cost = causes["Delay_Cost"].idxmax()

        st.subheader("Key Findings")
        observation("Most Frequent Delay Cause", f"{main_cause} accounts for {causes.loc[main_cause, 'Delayed_Shipments']:,} delayed shipments.")
        observation("Highest Financial Impact", f"{main_cost} has the highest estimated delay cost: ₹{causes.loc[main_cost, 'Delay_Cost']:,.0f}.")
        observation("Average Delay", f"The average delay across late shipments is {avg_delay:.1f} days.")

st.divider()
st.caption("Delivery-Delay Control Tower | Synthetic shipment data | 90-day analysis")
