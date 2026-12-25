import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Zippto Night Owl Dashboard", layout="wide")

# Data from Zippto Night Owl analysis
cities_df = pd.DataFrame({
    "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
    "Net GMV (INR)": [32123772, 29164027, 17017372, 16815853],
    "Orders per Store-Night": [45, 40, 23, 23],
    "Night Margin per Order (INR)": [None, None, -50.65, -52.14]
})

day_night_df = pd.DataFrame({
    "Segment": ["Night", "Day"],
    "AOV (INR)": [475.08, 575.30],
    "On-Time Delivery (%)": [80.31, 66.58],
    "Refund Rate (%)": [2.72, 1.81],
    "Margin per Order (INR)": [-21.52, 97.17],
    "Avg Rider Cost (INR)": [58, 35]
})

exp_df = pd.DataFrame({
    "Metric": [
        "Night Orders per User",
        "Contribution / Night Order (INR)",
        "Night Contribution / User (INR)",
        "Day + Night Contribution / User (INR)"
    ],
    "Control": [0.650, 62.0, 40.3, 371.8],
    "Free Delivery": [0.747, 37.0, 27.8, 364.4]
})

# Header
st.title("Zippto Night Owl: Unit Economics & Experiment Dashboard")
st.caption("Post-launch analysis (28 Sep – 22 Nov 2026) | Should Zippto deliver midnight to 4 AM?")

# Sidebar Filter
st.sidebar.header("Filters")
selected_cities = st.sidebar.multiselect(
    "Select Cities",
    options=cities_df["City"].tolist(),
    default=cities_df["City"].tolist()
)
filtered_cities = cities_df[cities_df["City"].isin(selected_cities)]

# Top KPIs
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Delivered Orders (All)", "316,981")
c2.metric("Night Share", "16.89%", "29,343 of 173,726")
c3.metric("Night Margin / Order", "-₹21.52", "vs Day ₹97.17", delta_color="inverse")
c4.metric("Night Repeat Rate", "85.72%", "7,687 of 8,968")
c5.metric("Free Delivery Lift", "+14.85%", "0.747 vs 0.650 orders/user")

st.divider()

# Row 1: City GMV & Day vs Night Margin
col1, col2 = st.columns(2)
with col1:
    st.subheader("Net GMV by City (Launch Period)")
    fig_gmv = px.bar(
        filtered_cities, x="City", y="Net GMV (INR)",
        color="City", text_auto=".3s",
        color_discrete_sequence=["#0F172A", "#F59E0B", "#3B82F6", "#EF4444"]
    )
    st.plotly_chart(fig_gmv, use_container_width=True)

with col2:
    st.subheader("Margin per Order: Night vs Day")
    fig_margin = px.bar(
        day_night_df, x="Segment", y="Margin per Order (INR)",
        color="Segment", text_auto=True,
        color_discrete_map={"Night": "#EF4444", "Day": "#10B981"}
    )
    st.plotly_chart(fig_margin, use_container_width=True)

# Row 2: Orders per Store-Night & Experiment Comparison
col3, col4 = st.columns(2)
with col3:
    st.subheader("Orders per Store-Night vs Break-Even (~47)")
    fig_be = px.bar(
        filtered_cities, x="City", y="Orders per Store-Night",
        text_auto=True, color_discrete_sequence=["#F59E0B"]
    )
    fig_be.add_hline(y=47, line_dash="dash", line_color="red", annotation_text="Break-even (~47)")
    st.plotly_chart(fig_be, use_container_width=True)

with col4:
    st.subheader("Experiment: Free Delivery vs Control")
    exp_melted = exp_df.melt(id_vars="Metric", var_name="Group", value_name="Value")
    fig_exp = px.bar(
        exp_melted, x="Metric", y="Value", color="Group",
        barmode="group", text_auto=True,
        color_discrete_map={"Control": "#0F172A", "Free Delivery": "#F59E0B"}
    )
    st.plotly_chart(fig_exp, use_container_width=True)

# Recommendation Callout
st.info(
    "**Recommendation:** End the night delivery-fee waiver. Keep Bengaluru nights, "
    "keep Mumbai on watch, and scale down or pause Gurugram and Hyderabad. Review in 4 weeks."
)
