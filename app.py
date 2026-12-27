import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import date
 
# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="EnerVision",
    page_icon="⚡",
    layout="wide"
)
 
# ---------------- DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071321, #0b1d2c);
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background: #0c1b2a;
}
h1, h2, h3 {
    color: #e6f7ff;
}
p, label, span {
    color: #cbd5e1;
}
div[data-testid="stMetric"] {
    background: #142b3d;
    border: 1px solid #1d5261;
    padding: 18px;
    border-radius: 14px;
}
div[data-testid="stMetricValue"] {
    color: #36e0c1;
}
.stButton button {
    background: #12b8a6;
    color: #061522;
    border-radius: 8px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)
 
# ---------------- HEADER ----------------
st.title("⚡ EnerVision")
st.caption("SMART ENERGY INTELLIGENCE | TOWARDS A NET-ZERO FUTURE")
st.divider()
 
# ---------------- SIDEBAR ----------------
st.sidebar.title("⚡ EnerVision")
st.sidebar.caption("Energy Intelligence Platform")
 
page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard",
        "AI Insights",
        "Block Monitoring",
        "Prepaid Tracker",
        "Solar Optimizer",
        "Net-Zero Analytics"
    ]
)
 
st.sidebar.divider()
st.sidebar.info("Demo mode: Data shown is simulated, not live meter data.")
 
# ---------------- DEMO DATA ----------------
np.random.seed(42)
 
days = pd.date_range(end=date.today(), periods=7)
blocks = ["Block 1", "Block 2", "Block 3"]
 
# Each block contains appliance-level readings. The appliance shares vary
# slightly by block and day while adding up to that block's daily usage.
appliance_profiles = {
    "Air Conditioner": 0.34,
    "Refrigerator": 0.12,
    "Geyser": 0.14,
    "Lights & Fans": 0.22,
    "Other Devices": 0.18
}
appliance_names = list(appliance_profiles.keys())
appliance_weights = np.array(list(appliance_profiles.values()))
 
block_appliance_data = []
 
for day in days:
    for block in blocks:
        block_daily_total = np.random.uniform(100, 300)
        appliance_shares = np.random.dirichlet(appliance_weights * 80)
 
        for appliance, share in zip(appliance_names, appliance_shares):
            block_appliance_data.append({
                "Date": day,
                "Block": block,
                "Appliance": appliance,
                "Energy (kWh)": round(block_daily_total * share, 2)
            })
 
block_appliance_df = pd.DataFrame(block_appliance_data)
 
# The block-level totals are derived from appliance readings so both views
# always reconcile with one another.
block_df = block_appliance_df.groupby(
    ["Date", "Block"], as_index=False
)["Energy (kWh)"].sum()
 
latest_date = block_appliance_df["Date"].max()
latest_appliance_df = (
    block_appliance_df[block_appliance_df["Date"] == latest_date]
    .groupby("Appliance", as_index=False)["Energy (kWh)"].sum()
)
latest_daily_usage = latest_appliance_df["Energy (kWh)"].sum()
 
total_block_consumption = block_df["Energy (kWh)"].sum()
daily_average = total_block_consumption / len(days)
blocks_monitored = len(blocks)
 
# ---------------- RECOMMENDATION ENGINE ----------------
def generate_recommendations(data, tariff=7.0):
    recommendations = []
    total = data["Energy (kWh)"].sum()
 
    if total > 0:
        for _, row in data.iterrows():
            appliance = row["Appliance"]
            usage = row["Energy (kWh)"]
            share = usage / total * 100
 
            if appliance == "Air Conditioner" and share >= 30:
                saving = usage * 0.15
                recommendations.append({
                    "category": "Cooling optimization",
                    "title": "Optimize air conditioner usage",
                    "description": (
                        f"Air conditioning accounts for {share:.1f}% "
                        "of electricity consumption across the monitored blocks. "
                        "Try setting a moderate temperature and cleaning "
                        "the AC filters regularly."
                    ),
                    "saving": saving,
                    "priority": "High"
                })
 
            elif appliance == "Geyser" and share >= 15:
                saving = usage * 0.15
                recommendations.append({
                    "category": "Heating optimization",
                    "title": "Reduce geyser energy consumption",
                    "description": (
                        "Use the geyser only when needed and avoid "
                        "keeping it switched on continuously."
                    ),
                    "saving": saving,
                    "priority": "Medium"
                })
 
            elif appliance == "Lights & Fans" and share >= 15:
                saving = usage * 0.10
                recommendations.append({
                    "category": "Lighting optimization",
                    "title": "Improve lighting efficiency",
                    "description": (
                        "Switch off unused lights and fans. "
                        "Consider energy-efficient LED lighting."
                    ),
                    "saving": saving,
                    "priority": "Medium"
                })
 
            elif appliance == "Other Devices" and share >= 10:
                saving = usage * 0.10
                recommendations.append({
                    "category": "Standby optimization",
                    "title": "Reduce standby electricity usage",
                    "description": (
                        "Disconnect chargers and devices that are "
                        "not being used."
                    ),
                    "saving": saving,
                    "priority": "Low"
                })
 
    return recommendations
 
 
# AI recommendations use the latest appliance readings from all blocks.
recommendations = generate_recommendations(latest_appliance_df)
potential_saving = sum(item["saving"] for item in recommendations)
potential_cost_saving = potential_saving * 7
 
# ---------------- DASHBOARD ----------------
if page == "Dashboard":
    st.subheader("Energy Overview")
    st.write("A unified view of energy consumption and appliance usage across all monitored blocks.")
 
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Block Consumption", f"{total_block_consumption:,.0f} kWh")
    c2.metric("Daily Average", f"{daily_average:,.1f} kWh")
    c3.metric("Blocks Monitored", str(blocks_monitored))
    c4.metric("Latest Day Usage", f"{latest_daily_usage:,.1f} kWh")
 
    st.divider()
    left, right = st.columns(2)
 
    with left:
        st.subheader("Daily Energy Consumption")
        daily = block_df.groupby("Date", as_index=False)["Energy (kWh)"].sum()
        fig = px.line(
            daily,
            x="Date",
            y="Energy (kWh)",
            markers=True,
            template="plotly_dark"
        )
        fig.update_traces(line_color="#20d9b5")
        st.plotly_chart(fig, use_container_width=True)
 
    with right:
        st.subheader("Block-wise Comparison")
        comparison = block_df.groupby(
            "Block", as_index=False
        )["Energy (kWh)"].sum()
        fig = px.bar(
            comparison,
            x="Block",
            y="Energy (kWh)",
            color="Block",
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)
 
    st.subheader("Appliance Consumption Across All Blocks")
    fig = px.pie(
        latest_appliance_df,
        names="Appliance",
        values="Energy (kWh)",
        hole=0.55,
        template="plotly_dark"
    )
    st.plotly_chart(fig, use_container_width=True)
 
    st.info("Explore AI Insights for automated energy-saving suggestions.")
 
# ---------------- AI INSIGHTS ----------------
elif page == "AI Insights":
    st.subheader("🧠 Intelligent Energy Insights")
    st.write(
        "EnerVision analyses appliance consumption across monitored blocks "
        "and identifies potential opportunities to save electricity."
    )
    st.caption(
        "Recommendation engine: transparent, rule-based analysis "
        "of simulated demonstration data."
    )
 
    c1, c2, c3 = st.columns(3)
    c1.metric("Latest Daily Usage", f"{latest_daily_usage:,.1f} kWh")
    c2.metric("Potential Daily Savings", f"{potential_saving:.2f} kWh")
    c3.metric("Potential Daily Cost Savings", f"₹{potential_cost_saving:.2f}")
 
    st.divider()
    st.subheader("Your Energy Recommendations")
 
    if recommendations:
        for item in recommendations:
            with st.container(border=True):
                col1, col2 = st.columns([4, 1])
 
                with col1:
                    st.markdown(f"### 💡 {item['title']}")
                    st.write(item["description"])
                    st.caption(f"Category: {item['category']}")
 
                with col2:
                    if item["priority"] == "High":
                        st.error("HIGH PRIORITY")
                    elif item["priority"] == "Medium":
                        st.warning("MEDIUM PRIORITY")
                    else:
                        st.info("LOW PRIORITY")
 
                    st.metric("Possible saving", f"{item['saving']:.2f} kWh/day")
 
        st.divider()
        st.subheader("Estimated Savings Potential")
        st.success(
            f"Following all these suggestions could save approximately "
            f"{potential_saving * 30:.1f} kWh per month and "
            f"₹{potential_cost_saving * 30:.0f} per month."
        )
    else:
        st.success("No recommendations triggered by the current demo thresholds.")
 
    st.subheader("Appliance Consumption Analysis")
    analysis = latest_appliance_df.copy()
    if latest_daily_usage > 0:
        analysis["Share (%)"] = (
            analysis["Energy (kWh)"] / latest_daily_usage * 100
        ).round(1)
    else:
        analysis["Share (%)"] = 0.0
 
    fig = px.bar(
        analysis,
        x="Appliance",
        y="Share (%)",
        color="Share (%)",
        color_continuous_scale="Teal",
        template="plotly_dark",
        title="Share of Electricity Consumption Across All Blocks"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(analysis, use_container_width=True)
    st.caption(
        "Savings are illustrative estimates based on assumed "
        "reduction percentages, not guaranteed results."
    )
 
# ---------------- BLOCK MONITORING ----------------
elif page == "Block Monitoring":
    st.subheader("🏢 Block & Appliance Monitoring")
    st.write(
        "Select a block to view its energy trend and the appliances "
        "contributing to its electricity consumption."
    )
 
    selected_block = st.selectbox("Select block", blocks, index=0)
 
    selected_block_history = block_df[
        block_df["Block"] == selected_block
    ].copy()
    selected_block_latest = block_appliance_df[
        (block_appliance_df["Block"] == selected_block)
        & (block_appliance_df["Date"] == latest_date)
    ].copy()
    selected_block_total = selected_block_latest["Energy (kWh)"].sum()
 
    c1, c2, c3 = st.columns(3)
    c1.metric("Latest Daily Consumption", f"{selected_block_total:,.1f} kWh")
    c2.metric("Estimated Daily Cost", f"₹{selected_block_total * 7:,.2f}")
    c3.metric("Appliances Tracked", str(selected_block_latest["Appliance"].nunique()))
 
    st.divider()
    left, right = st.columns(2)
 
    with left:
        st.subheader(f"{selected_block} - Daily Energy Trend")
        fig = px.line(
            selected_block_history,
            x="Date",
            y="Energy (kWh)",
            markers=True,
            template="plotly_dark"
        )
        fig.update_traces(line_color="#20d9b5")
        st.plotly_chart(fig, use_container_width=True)
 
    with right:
        st.subheader(f"{selected_block} - Appliance Breakdown")
        fig = px.pie(
            selected_block_latest,
            names="Appliance",
            values="Energy (kWh)",
            hole=0.45,
            template="plotly_dark"
        )
        st.plotly_chart(fig, use_container_width=True)
 
    st.subheader(f"Appliance Usage Details - {selected_block}")
    appliance_details = selected_block_latest[
        ["Appliance", "Energy (kWh)"]
    ].sort_values("Energy (kWh)", ascending=False)
    st.dataframe(appliance_details, use_container_width=True, hide_index=True)
 
    st.subheader(f"{selected_block} - Daily Consumption Records")
    st.dataframe(
        selected_block_history.sort_values("Date", ascending=False),
        use_container_width=True,
        hide_index=True
    )
 
    st.subheader("Upload Your Energy Data")
    st.caption(
        "For appliance-level data, use columns: date, hour, block, appliance, energy_kwh. "
        "Legacy files with date, hour, building, energy_kwh are also accepted."
    )
    uploaded = st.file_uploader(
        "Upload CSV file",
        type=["csv"],
        key="block_energy_csv_upload"
    )
 
    if uploaded:
        try:
            custom_df = pd.read_csv(uploaded)
            custom_df.columns = [str(column).strip().lower() for column in custom_df.columns]
            required_common = {"date", "hour", "energy_kwh"}
            has_location = "block" in custom_df.columns or "building" in custom_df.columns
 
            if required_common.issubset(custom_df.columns) and has_location:
                if "building" in custom_df.columns and "block" not in custom_df.columns:
                    custom_df = custom_df.rename(columns={"building": "block"})
 
                st.success("CSV uploaded and validated successfully!")
                if "appliance" in custom_df.columns:
                    st.caption("Appliance-level CSV detected.")
                else:
                    st.caption(
                        "Legacy block-level CSV detected. Add an 'appliance' column "
                        "to include appliance-level details."
                    )
                st.dataframe(custom_df, use_container_width=True, hide_index=True)
            else:
                st.error(
                    "CSV must contain date, hour, energy_kwh, and either "
                    "block or building. An appliance column is recommended "
                    "for appliance-level monitoring."
                )
        except Exception as e:
            st.error(f"Could not read CSV: {e}")
 
# ---------------- PREPAID TRACKER ----------------
elif page == "Prepaid Tracker":
    st.subheader("💳 Smart Prepaid Electricity Tracker")
 
    balance = st.number_input(
        "Current prepaid balance (₹)",
        min_value=0.0,
        value=1000.0,
        step=100.0
    )
    tariff = st.number_input(
        "Electricity tariff (₹ per kWh)",
        min_value=0.1,
        value=7.0,
        step=0.5
    )
    daily_usage = st.number_input(
        "Average daily usage (kWh)",
        min_value=0.1,
        value=8.0,
        step=0.5
    )
 
    daily_cost = tariff * daily_usage
    remaining_days = balance / daily_cost
 
    c1, c2, c3 = st.columns(3)
    c1.metric("Daily Cost", f"₹{daily_cost:.2f}")
    c2.metric("Remaining Balance", f"₹{balance:.2f}")
    c3.metric("Estimated Days Left", f"{remaining_days:.1f}")
 
    if remaining_days <= 3:
        st.error("⚠️ Low balance warning! Recharge soon.")
    elif remaining_days <= 7:
        st.warning("Your balance may need attention soon.")
    else:
        st.success("Your estimated balance is sufficient.")
 
# ---------------- SOLAR OPTIMIZER ----------------
elif page == "Solar Optimizer":
    st.subheader("☀️ Solar Energy Optimizer")
 
    capacity = st.slider(
        "Proposed solar capacity (kW)",
        1, 20, 5
    )
    sunlight = st.slider(
        "Average effective sunlight (hours/day)",
        2, 8, 5
    )
 
    generation = capacity * sunlight * 0.8
    monthly_generation = generation * 30
    savings = monthly_generation * 7
 
    c1, c2, c3 = st.columns(3)
    c1.metric("Daily Solar Generation", f"{generation:.1f} kWh")
    c2.metric("Monthly Generation", f"{monthly_generation:.0f} kWh")
    c3.metric("Estimated Monthly Savings", f"₹{savings:,.0f}")
 
    st.info(
        "Illustrative estimate using an 80% performance factor "
        "and ₹7/kWh tariff. Actual output depends on system design, "
        "weather and electricity tariff."
    )
 
# ---------------- NET ZERO ANALYTICS ----------------
elif page == "Net-Zero Analytics":
    st.subheader("🌱 Net-Zero & Carbon Analytics")
 
    consumption = st.number_input(
        "Electricity consumption (kWh)",
        min_value=0.0,
        value=500.0,
        step=50.0
    )
    emission_factor = st.number_input(
        "Emission factor (kg CO₂ per kWh)",
        min_value=0.0,
        value=0.7,
        step=0.05
    )
    reduction = st.slider(
        "Target energy reduction (%)",
        0, 50, 15
    )
 
    emissions = consumption * emission_factor
    avoided = emissions * reduction / 100
 
    c1, c2, c3 = st.columns(3)
    c1.metric("Estimated Emissions", f"{emissions:.1f} kg CO₂")
    c2.metric("Potential Avoided Emissions", f"{avoided:.1f} kg CO₂")
    c3.metric("Target Reduction", f"{reduction}%")
 
    st.progress(reduction / 100)
    st.success(
        f"Achieving the selected reduction could avoid "
        f"approximately {avoided:.1f} kg CO₂."
    )
    st.caption(
        "Emission factor is illustrative. Use an appropriate "
        "official grid emission factor for real reporting."
    )
 
# ---------------- FOOTER ----------------
st.divider()
st.caption("EnerVision | Smart Energy Intelligence for a Sustainable Future")
