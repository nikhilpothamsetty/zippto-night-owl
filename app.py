import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------- PAGE CONFIG & CUSTOM CSS ----------------
st.set_page_config(
    page_title="Zippto Night Owl | Executive BI Dashboard",
    page_icon="🦉",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main { background-color: #F8FAFC; }
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        padding: 16px 20px;
        border-radius: 10px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .callout-box {
        background-color: #0F172A;
        color: #F8FAFC;
        padding: 20px 24px;
        border-radius: 10px;
        border-left: 6px solid #F59E0B;
        margin-top: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ---------------- CONFIRMED DATA ----------------
cities_df = pd.DataFrame({
    "City": ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"],
    "Net GMV (INR)": [32123772, 29164027, 17017372, 16815853],
    "Orders per Store-Night": [45, 40, 23, 23],
    "Night Margin per Order (INR)": [None, None, -50.65, -52.14],
    "Status": ["Keep (Clears BE)", "Watch (~BE)", "Scale Down / Pause", "Scale Down / Pause"]
})

day_night_df = pd.DataFrame({
    "Segment": ["Night", "Day"],
    "AOV (INR)": [475.08, 575.30],
    "On-Time Delivery (%)": [80.31, 66.58],
    "Refund Rate (%)": [2.72, 1.81],
    "Margin per Order (Excl. Refund)": [-21.52, 97.17],
    "Margin per Order (Incl. Refund)": [-24.36, 94.88],
    "Avg Rider Cost (INR)": [58.0, 35.0]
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

all_answers_df = pd.DataFrame([
    ("Q1", "Total Delivered Orders (All)", "316,981", "Cleaned, non-test delivered orders"),
    ("Q2", "City Net GMV Ranking", "BLR ₹3.21Cr | MUM ₹2.92Cr | GGN ₹1.70Cr | HYD ₹1.68Cr", "Post-launch net of refunds"),
    ("Q3", "Night Order Share", "16.89% (29,343 / 173,726)", "Midnight to 4 AM IST"),
    ("Q4", "Average Order Value (AOV)", "Night ₹475.08 vs Day ₹575.30", "₹100.22 lower at night"),
    ("Q5", "On-Time Delivery %", "Night 80.31% vs Day 66.58%", "+13.73 pp better at night"),
    ("Q6", "Net Margin per Order", "Night -₹21.52 vs Day ₹97.17", "Incl. refund: -₹24.36 vs ₹94.88"),
    ("Q7", "Worst Night Margin City", "Hyderabad (-₹52.14)", "Gurugram close at -₹50.65"),
    ("Q8", "Night Repeat Rate", "85.72% (7,687 / 8,968)", "Customers with 2+ night orders"),
    ("Q9", "Refund Rate %", "Night 2.72% vs Day 1.81%", "+0.91 pp higher at night"),
    ("Q10", "Duplicates Removed", "3,702", "Deduplicated on order_id"),
    ("Q11", "UTC Timestamps Converted", "102,224", "Converted UTC (+5:30) to IST"),
    ("Q12", "Free Delivery Order Lift", "+14.85% (0.747 vs 0.650)", "95% CI approx. 10% to 20%")
], columns=["#", "Business Question", "Answer", "Notes"])

# ---------------- SIDEBAR CONTROLS ----------------
with st.sidebar:
    st.title("🦉 Zippto Night Owl")
    st.caption("India AI Open • Round 2 Analytics")
    st.divider()

    st.subheader("Global Filters")
    selected_cities = st.multiselect(
        "Filter Cities",
        options=cities_df["City"].tolist(),
        default=cities_df["City"].tolist()
    )
    margin_mode = st.radio(
        "Margin Calculation Basis",
        options=["Excl. Refunded Margin (Cost Sheet)", "Incl. Refunded Margin Deduction"],
        index=0
    )
    show_be_line = st.toggle("Show Break-Even Line (~47 orders)", value=True)

    st.divider()
    st.subheader("Data Quality Summary")
    st.write("• **Duplicates removed:** 3,702")
    st.write("• **UTC → IST converted:** 102,224")
    st.write("• **Launch window:** 28 Sep – 22 Nov 2026 (56 nights)")
    st.write("• **Store fixed cost:** ₹2,300 / store-night")

filtered_cities = cities_df[cities_df["City"].isin(selected_cities)]
margin_col = "Margin per Order (Excl. Refund)" if "Excl." in margin_mode else "Margin per Order (Incl. Refund)"
night_margin_val = -21.52 if "Excl." in margin_mode else -24.36
day_margin_val = 97.17 if "Excl." in margin_mode else 94.88

# ---------------- HEADER ----------------
st.title("Zippto Night Owl: Executive Profitability & Experiment Dashboard")
st.markdown("**Verdict:** Night delivery lost **~₹6.3 lakh** over 8 weeks. **End the free delivery waiver**, keep **Bengaluru**, watch **Mumbai**, and scale down **Gurugram & Hyderabad**.")

# ---------------- TABS ----------------
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Executive Overview",
    "💰 Unit Economics & Cities",
    "🧪 A/B Experiment & Retention",
    "🎯 Simulator & All 12 Answers"
])

# ==================== TAB 1: EXECUTIVE OVERVIEW ====================
with tab1:
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Delivered Orders (All)", "316,981", "Launch: 173,726")
    k2.metric("Night Share", "16.89%", "29,343 orders")
    k3.metric("Night Margin / Order", f"-₹{abs(night_margin_val):.2f}", f"vs Day ₹{day_margin_val:.2f}", delta_color="inverse")
    k4.metric("Night On-Time %", "80.31%", "+13.73 pp vs Day")
    k5.metric("Free Delivery Lift", "+14.85%", "0.747 vs 0.650/user")

    st.write("")
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Net GMV by City (Post-Launch)")
        fig_gmv = px.bar(
            filtered_cities, x="City", y="Net GMV (INR)",
            color="Status", text_auto=".3s",
            color_discrete_map={
                "Keep (Clears BE)": "#10B981",
                "Watch (~BE)": "#F59E0B",
                "Scale Down / Pause": "#EF4444"
            }
        )
        fig_gmv.update_layout(height=360, legend_title_text="City Decision", yaxis_title="Net GMV (₹)")
        st.plotly_chart(fig_gmv, use_container_width=True)

    with c2:
        st.subheader("Orders per Store-Night vs Break-Even")
        fig_be = px.bar(
            filtered_cities, x="City", y="Orders per Store-Night",
            color="City", text_auto=True,
            color_discrete_sequence=["#0F172A", "#F59E0B", "#3B82F6", "#EF4444"]
        )
        if show_be_line:
            fig_be.add_hline(y=47, line_dash="dash", line_color="#EF4444", annotation_text="Break-even (~47 orders/store-night)")
        fig_be.update_layout(height=360, showlegend=False, yaxis_title="Orders / Store-Night")
        st.plotly_chart(fig_be, use_container_width=True)

    # Trend Snapshot (Week 1 vs Week 8)
    st.subheader("Weekly Night Order Volume Snapshot (Habit vs Growth)")
    wk_df = pd.DataFrame({"Week": ["Week 1 (Launch)", "Week 8 (Latest)"], "Night Orders": [3946, 3538]})
    fig_wk = px.bar(wk_df, x="Week", y="Night Orders", text_auto=True, color="Week",
                    color_discrete_map={"Week 1 (Launch)": "#0F172A", "Week 8 (Latest)": "#EF4444"})
    fig_wk.update_layout(height=280, showlegend=False)
    st.plotly_chart(fig_wk, use_container_width=True)

# ==================== TAB 2: UNIT ECONOMICS & CITIES ====================
with tab2:
    st.subheader("Night vs Day Operational & Economic Comparison")
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        fig_aov = px.bar(day_night_df, x="Segment", y="AOV (INR)", color="Segment", text_auto=True,
                         color_discrete_map={"Night": "#0F172A", "Day": "#F59E0B"}, title="Average Order Value (₹)")
        fig_aov.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig_aov, use_container_width=True)

    with col_b:
        fig_ot = px.bar(day_night_df, x="Segment", y="On-Time Delivery (%)", color="Segment", text_auto=True,
                        color_discrete_map={"Night": "#10B981", "Day": "#64748B"}, title="On-Time Delivery Rate (%)")
        fig_ot.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig_ot, use_container_width=True)

    with col_c:
        fig_ref = px.bar(day_night_df, x="Segment", y="Refund Rate (%)", color="Segment", text_auto=True,
                         color_discrete_map={"Night": "#EF4444", "Day": "#10B981"}, title="Refund Rate (%)")
        fig_ref.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig_ref, use_container_width=True)

    st.divider()
    col_w, col_m = st.columns([3, 2])
    with col_w:
        st.subheader("Night Order Margin Bridge (Waterfall)")
        fig_wf = go.Figure(go.Waterfall(
            orientation="v",
            measure=["relative", "relative", "relative", "total"],
            x=["Contribution Before Store Cost", "Store Fixed Cost / Order", "Refund Margin Adj.", "Net Night Margin / Order"],
            y=[49.0, -70.52, -2.84 if "Incl." in margin_mode else 0.0, 0],
            text=["+₹49.0", "-₹70.52", "-₹2.84" if "Incl." in margin_mode else "₹0.00", f"₹{night_margin_val:.2f}"],
            connector={"line": {"color": "rgb(63, 63, 63)"}},
            decreasing={"marker": {"color": "#EF4444"}},
            increasing={"marker": {"color": "#10B981"}},
            totals={"marker": {"color": "#0F172A"}}
        ))
        fig_wf.update_layout(height=360, yaxis_title="₹ per Order")
        st.plotly_chart(fig_wf, use_container_width=True)

    with col_m:
        st.subheader("City Status & Known Night Margins")
        st.dataframe(filtered_cities, use_container_width=True, hide_index=True)
        st.caption("*Hyderabad (-₹52.14) and Gurugram (-₹50.65) are the largest loss-makers per order.*")

# ==================== TAB 3: EXPERIMENT & RETENTION ====================
with tab3:
    e1, e2, e3, e4 = st.columns(4)
    e1.metric("Control Orders / User", "0.650")
    e2.metric("Free Delivery Orders / User", "0.747", "+14.85% lift")
    e3.metric("Total Contrib. / User (Control)", "₹371.8", "Day + Night")
    e4.metric("Total Contrib. / User (Free Del.)", "₹364.4", "-₹7.4 vs Control", delta_color="inverse")

    st.write("")
    ec1, ec2 = st.columns([3, 2])
    with ec1:
        st.subheader("A/B Test: Free Delivery vs Control")
        exp_melted = exp_df.melt(id_vars="Metric", var_name="Group", value_name="Value")
        fig_exp = px.bar(
            exp_melted, x="Metric", y="Value", color="Group", barmode="group", text_auto=True,
            color_discrete_map={"Control": "#0F172A", "Free Delivery": "#F59E0B"}
        )
        fig_exp.update_layout(height=380)
        st.plotly_chart(fig_exp, use_container_width=True)

    with ec2:
        st.subheader("Night Customer Retention (Q8)")
        ret_df = pd.DataFrame({"Cohort": ["Repeat (2+ Orders)", "One-Time Order"], "Customers": [7687, 8968 - 7687]})
        fig_ret = px.pie(ret_df, names="Cohort", values="Customers", hole=0.55,
                         color_discrete_sequence=["#10B981", "#CBD5E1"])
        fig_ret.update_layout(height=380, annotations=[dict(text="85.72%<br>Repeat", x=0.5, y=0.5, font_size=18, showarrow=False)])
        st.plotly_chart(fig_ret, use_container_width=True)

# ==================== TAB 4: SIMULATOR & ALL 12 ANSWERS ====================
with tab4:
    st.subheader("🎯 Interactive Store Break-Even Simulator")
    st.caption("Adjust contribution per night order and fixed store cost to test scenarios for Gurugram, Hyderabad, Mumbai, and Bengaluru.")

    s1, s2, s3 = st.columns(3)
    contrib_input = s1.slider("Contribution per Night Order (₹, before store cost)", min_value=20, max_value=100, value=49, step=1)
    store_cost_input = s2.slider("Fixed Cost per Store-Night (₹)", min_value=1000, max_value=3500, value=2300, step=100)
    orders_input = s3.slider("Orders per Store-Night", min_value=10, max_value=80, value=33, step=1)

    breakeven_orders = store_cost_input / contrib_input
    net_profit_per_store = (orders_input * contrib_input) - store_cost_input
    net_margin_per_order = net_profit_per_store / orders_input

    r1, r2, r3 = st.columns(3)
    r1.metric("Break-Even Orders / Store-Night", f"{breakeven_orders:.1f} orders")
    r2.metric("Store-Night Net Profit", f"₹{net_profit_per_store:,.0f}",
              delta="Profitable" if net_profit_per_store >= 0 else "Loss",
              delta_color="normal" if net_profit_per_store >= 0 else "inverse")
    r3.metric("Net Margin / Order", f"₹{net_margin_per_order:.2f}")

    st.divider()
    st.subheader("All 12 Verified SQL Answers (Reference Table)")
    st.dataframe(all_answers_df, use_container_width=True, hide_index=True)

    st.markdown("""
    <div class="callout-box">
        <h4 style="margin:0 0 8px 0; color:#F59E0B;">Executive Action Plan (4-Week Review)</h4>
        <ol style="margin:0; padding-left:20px;">
            <li><strong>End the night delivery-fee waiver</strong> immediately (it lowers contribution per user by ~₹7).</li>
            <li><strong>Keep Bengaluru nights</strong> — clears break-even at control demand and margin.</li>
            <li><strong>Keep Mumbai on watch</strong> — sits near break-even under control economics.</li>
            <li><strong>Scale down or pause Gurugram and Hyderabad</strong> (or consolidate to 2 stores per city if demand transfers).</li>
            <li><strong>Re-evaluate in 4 weeks</strong> on orders/store-night, contribution/order, and repeat rate.</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)
