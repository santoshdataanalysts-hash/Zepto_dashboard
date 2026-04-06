import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

#PAGE CONFIG
col1, col2 = st.columns([1,6])

with col1:
    st.image("Zepto.png", width=110)

with col2:
    st.markdown("""
<style>

/* Sticky Header */
.header-container {
    position: sticky;
    top: 0;
    z-index: 999;
    background: linear-gradient(90deg, #4a148c, #7b1fa2);
    padding: 12px 20px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    gap: 15px;
    box-shadow: 0px 4px 20px rgba(0,0,0,0.3);
    animation: fadeIn 1s ease-in-out;
}

/* Animation */
@keyframes fadeIn {
    from {opacity: 0; transform: translateY(-10px);}
    to {opacity: 1; transform: translateY(0);}
}

/* Text Style */
.header-text {
    font-size: 24px;
    font-weight: 600;
    color: white;
    letter-spacing: 1px;
    text-shadow: 2px 2px 10px rgba(0,0,0,0.5);
}

</style>

<div class="header-container">
    <div class="header-text">
        SANTOSH ZEPTO ANALYTICS DASHBOARD
    </div>
</div>

""", unsafe_allow_html=True)


# Load data
df = pd.read_csv("zepto_data.csv", encoding='latin1')
df.columns = df.columns.str.strip()

# Clean
df = df.dropna()
df = df[df["Product Name"] != "Product Name"]

# Columns
product = "Product Name"
category = "Category"
city = "City"
price = "Current Price"

# Sidebar Filters
st.sidebar.header("Filters")

selected_category = st.sidebar.multiselect(
    "Select Category", df[category].unique(), default=df[category].unique()
)

selected_city = st.sidebar.multiselect(
    "Select City", df[city].unique(), default=df[city].unique()
)

search = st.sidebar.text_input("Search Product")

#Date filter
if "Date" in df.columns:
    df["Date"] = pd.to_datetime(df["Date"])

    date_range = st.sidebar.date_input(
        "Select Date Range",
        [df["Date"].min(), df["Date"].max()]
    )


# Filter data
filtered_df = df[
    (df[category].isin(selected_category)) &
    (df[city].isin(selected_city))
]

# Apply date filter
if "Date" in df.columns and len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df = filtered_df[
        (filtered_df["Date"] >= str(start_date)) &
        (filtered_df["Date"] <= str(end_date))
    ]

#KPI CARDS
col1, col2, col3, col4 = st.columns(4)

col1.metric("📦 Orders", int(filtered_df["Orders"].sum()))
col2.metric("💰 Revenue", int(filtered_df["Total Revenue"].sum()))
col3.metric("💲 Avg Price", round(filtered_df[price].mean(), 2))
col4.metric("🏙️ Cities", filtered_df[city].nunique())

#Trend (Orders vs Revenue)
import plotly.graph_objects as go

trend = filtered_df.groupby(city)[["Orders", "Total Revenue"]].sum().reset_index()

fig = go.Figure()

fig.add_trace(go.Bar(
    x=trend[city],
    y=trend["Orders"],
    name="Orders",
    yaxis='y1'
))

fig.add_trace(go.Scatter(
    x=trend[city],
    y=trend["Total Revenue"],
    name="Revenue",
    yaxis='y2',
    mode='lines+markers'
))

fig.update_layout(
    title="Orders vs Revenue (Dual Axis)",
    yaxis=dict(title="Orders"),
    yaxis2=dict(title="Revenue", overlaying='y', side='right')
)

st.plotly_chart(fig, use_container_width=True)

#Daily Trend
if "Date" in filtered_df.columns:
    daily = filtered_df.groupby("Date")["Total Revenue"].sum().reset_index()

    fig = px.line(
        daily,
        x="Date",
        y="Total Revenue",
        title="Daily Revenue Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

fig.update_layout(
    template="plotly_dark",
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color="white")
)

#Top Products
st.markdown("<h3 style='color:white;'>Top Products</h3>", unsafe_allow_html=True)

top_products = (
    filtered_df.groupby("Product Name")["Total Revenue"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
    .reset_index()
)

fig = px.bar(
    top_products,
    x="Total Revenue",
    y="Product Name",
    orientation='h',
    title="Top 10 Products by Revenue"
)

st.plotly_chart(fig, use_container_width=True)

#Top Category
top_cat = (
    filtered_df.groupby("Category")["Total Revenue"]
    .sum()
    .sort_values(ascending=False)
    .index[0]
)

st.success(f"Top Category: {top_cat}")

#Category Analysis
st.write("### Category Analysis")

category_sales = (
    filtered_df.groupby("Category")["Total Revenue"]
    .sum()
    .reset_index()
)

fig = px.pie(
    category_sales,
    values="Total Revenue",
    names="Category",
    title="Category Revenue Distribution"
)

st.plotly_chart(fig, use_container_width=True)

# Pie
category_sales = filtered_df.groupby("Category")["Total Revenue"].sum()

fig.update_layout(
    template="plotly_dark",
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(color="white")
)

#Price Distribution
fig = px.histogram(
    filtered_df,
    x=price,
    nbins=30,
    title="Price Distribution"
)

st.plotly_chart(fig, use_container_width=True)

#Data Table
st.write("### Data")
st.dataframe(filtered_df)

st.subheader("Category Revenue Distribution")


#Download
st.download_button(
    "Download Data",
    data=filtered_df.to_csv(index=False),
    file_name="report.csv"
)
import io

buffer = io.BytesIO()
filtered_df.to_excel(buffer, index=False)

st.download_button(
    "Download Excel",
    data=buffer,
    file_name="report.xlsx"
)

st.write(filtered_df[product].value_counts())