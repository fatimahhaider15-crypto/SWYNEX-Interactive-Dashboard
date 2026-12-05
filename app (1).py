import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Cafe Sales Interactive Dashboard | SWYNEX",
    page_icon="☕",
    layout="wide",
)

st.markdown(
    "<style>div[data-testid='stMetric']{background-color:#f8f9fa;border:1px solid #e9ecef;padding:14px 18px;border-radius:10px;}</style>",
    unsafe_allow_html=True,
)


@st.cache_data
def load_data(file_source) -> pd.DataFrame:
    df = pd.read_csv(file_source)
    df["Transaction Date"] = pd.to_datetime(df["Transaction Date"])
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(0).astype(int)
    df["Price Per Unit"] = pd.to_numeric(df["Price Per Unit"], errors="coerce").fillna(0.0)
    df["Total Spent"] = pd.to_numeric(df["Total Spent"], errors="coerce").fillna(0.0)
    df["Month"] = df["Transaction Date"].dt.to_period("M").astype(str)
    df["Day of Week"] = df["Transaction Date"].dt.day_name()
    return df


st.title("☕ Cafe Sales Performance Dashboard")
st.caption("SWYNEX Internship — Task 3: Interactive Dashboard (2023 Cafe Sales Dataset)")

possible_paths = [
    "/content/cleaned_cafe_sales (1).csv",
    "cleaned_cafe_sales (1).csv",
    "cleaned_cafe_sales.csv",
]
csv_path = next((p for p in possible_paths if os.path.exists(p)), None)

if csv_path:
    df = load_data(csv_path)
else:
    uploaded = st.sidebar.file_uploader("Upload cleaned_cafe_sales.csv", type=["csv"])
    if uploaded is None:
        st.info("Please place `cleaned_cafe_sales.csv` in the project folder or upload it from the sidebar.")
        st.stop()
    df = load_data(uploaded)

# --- Sidebar Filters ---
st.sidebar.header("🔍 Dashboard Filters")

min_date = df["Transaction Date"].min().date()
max_date = df["Transaction Date"].max().date()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

exclude_unknown = st.sidebar.checkbox(
    "Exclude 'Unknown' Categories",
    value=False,
    help="Hide rows where Item, Payment Method, or Location is 'Unknown'",
)

items_list = sorted(df["Item"].unique().tolist())
selected_items = st.sidebar.multiselect("Select Item(s)", items_list, default=items_list)

payments_list = sorted(df["Payment Method"].unique().tolist())
selected_payments = st.sidebar.multiselect(
    "Payment Method", payments_list, default=payments_list
)

locations_list = sorted(df["Location"].unique().tolist())
selected_locations = st.sidebar.multiselect(
    "Order Location", locations_list, default=locations_list
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

filtered_df = df[
    (df["Transaction Date"].dt.date >= start_date)
    & (df["Transaction Date"].dt.date <= end_date)
    & (df["Item"].isin(selected_items))
    & (df["Payment Method"].isin(selected_payments))
    & (df["Location"].isin(selected_locations))
]

if exclude_unknown:
    filtered_df = filtered_df[
        (filtered_df["Item"] != "Unknown")
        & (filtered_df["Payment Method"] != "Unknown")
        & (filtered_df["Location"] != "Unknown")
    ]

if filtered_df.empty:
    st.warning("No records match the selected filters. Please adjust or reset your filters.")
    st.stop()

# --- KPI Cards ---
total_revenue = filtered_df["Total Spent"].sum()
total_tx = filtered_df["Transaction ID"].nunique()
total_units = filtered_df["Quantity"].sum()
aov = total_revenue / total_tx if total_tx else 0.0
top_item = filtered_df.groupby("Item")["Total Spent"].sum().idxmax()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
k2.metric("🧾 Total Orders", f"{total_tx:,}")
k3.metric("📦 Units Sold", f"{total_units:,}")
k4.metric("📊 Avg Order Value", f"${aov:,.2f}")
k5.metric("🏆 Top Revenue Item", top_item)

st.divider()

# --- Row 1 ---
col1, col2 = st.columns((1.2, 1))

with col1:
    st.subheader("📈 Monthly Revenue Trend")
    monthly = (
        filtered_df.groupby("Month", as_index=False)
        .agg(Revenue=("Total Spent", "sum"), Orders=("Transaction ID", "count"))
        .sort_values("Month")
    )
    fig_month = px.line(
        monthly,
        x="Month",
        y="Revenue",
        markers=True,
        hover_data={"Orders": True, "Revenue": ":,.2f"},
        color_discrete_sequence=["#6F4E37"],
    )
    fig_month.update_layout(
        xaxis_title="Month",
        yaxis_title="Revenue ($)",
        margin=dict(l=10, r=10, t=20, b=10),
    )
    st.plotly_chart(fig_month, width="stretch")

with col2:
    st.subheader("🥗 Revenue by Item")
    item_df = (
        filtered_df.groupby("Item", as_index=False)
        .agg(Revenue=("Total Spent", "sum"), Units=("Quantity", "sum"))
        .sort_values("Revenue", ascending=True)
    )
    fig_item = px.bar(
        item_df,
        x="Revenue",
        y="Item",
        orientation="h",
        text="Revenue",
        hover_data={"Units": True},
        color="Revenue",
        color_continuous_scale="YlOrBr",
    )
    fig_item.update_traces(texttemplate="$%{text:,.0f}", textposition="outside")
    fig_item.update_layout(
        coloraxis_showscale=False,
        xaxis_title="Revenue ($)",
        yaxis_title="",
        margin=dict(l=10, r=40, t=20, b=10),
    )
    st.plotly_chart(fig_item, width="stretch")

# --- Row 2 ---
c1, c2, c3 = st.columns(3)

with c1:
    st.subheader("💳 Payment Methods")
    pay_df = filtered_df.groupby("Payment Method", as_index=False).agg(
        Revenue=("Total Spent", "sum"), Orders=("Transaction ID", "count")
    )
    fig_pay = px.pie(
        pay_df,
        names="Payment Method",
        values="Orders",
        hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig_pay.update_layout(margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig_pay, width="stretch")

with c2:
    st.subheader("🏪 Sales by Location")
    loc_df = (
        filtered_df.groupby("Location", as_index=False)
        .agg(Revenue=("Total Spent", "sum"), Orders=("Transaction ID", "count"))
        .sort_values("Revenue", ascending=False)
    )
    fig_loc = px.bar(
        loc_df,
        x="Location",
        y="Revenue",
        text="Revenue",
        color="Location",
        color_discrete_sequence=["#A67B5B", "#6F4E37", "#C4A484"],
    )
    fig_loc.update_traces(texttemplate="$%{text:,.0f}", textposition="outside")
    fig_loc.update_layout(
        showlegend=False,
        xaxis_title="",
        yaxis_title="Revenue ($)",
        margin=dict(l=10, r=10, t=20, b=10),
    )
    st.plotly_chart(fig_loc, width="stretch")

with c3:
    st.subheader("📅 Revenue by Day of Week")
    day_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    dow_df = (
        filtered_df.groupby("Day of Week", as_index=False)["Total Spent"]
        .sum()
        .rename(columns={"Total Spent": "Revenue"})
    )
    dow_df["Day of Week"] = pd.Categorical(
        dow_df["Day of Week"], categories=day_order, ordered=True
    )
    dow_df = dow_df.sort_values("Day of Week")
    fig_dow = px.bar(
        dow_df,
        x="Day of Week",
        y="Revenue",
        color="Revenue",
        color_continuous_scale="Brwnyl",
    )
    fig_dow.update_layout(
        coloraxis_showscale=False,
        xaxis_title="",
        yaxis_title="Revenue ($)",
        margin=dict(l=10, r=10, t=20, b=10),
    )
    st.plotly_chart(fig_dow, width="stretch")

# --- Key Findings ---
st.divider()
st.subheader("💡 Key Insights (Filtered Data)")

best_month_row = monthly.loc[monthly["Revenue"].idxmax()]
top_qty_item = filtered_df.groupby("Item")["Quantity"].sum().idxmax()
top_qty_val = filtered_df.groupby("Item")["Quantity"].sum().max()
best_day_row = dow_df.loc[dow_df["Revenue"].idxmax()]

st.markdown(
    f"""
- **Highest Revenue Item:** `{top_item}` generated the highest total revenue.
- **Most Popular by Volume:** `{top_qty_item}` is the top-selling item (**{top_qty_val:,} units**).
- **Peak Sales Month:** `{best_month_row['Month']}` recorded the highest revenue at **${best_month_row['Revenue']:,.2f}**.
- **Best Day of Week:** `{best_day_row['Day of Week']}` led weekly sales with **${best_day_row['Revenue']:,.2f}**.
"""
)

with st.expander("📄 View Filtered Dataset & Download CSV"):
    st.dataframe(filtered_df.head(200), width="stretch")
    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered CSV",
        data=csv_bytes,
        file_name="filtered_cafe_sales.csv",
        mime="text/csv",
    )
