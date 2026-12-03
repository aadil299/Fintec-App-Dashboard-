
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Investment Robo Advisor",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #e5e7eb;
    padding: 15px;
    border-radius: 10px;
}
h1 {
    color: #17365D;
}
h2, h3 {
    color: #24476b;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# INVESTMENT ASSUMPTIONS
# --------------------------------------------------

ASSETS = {
    "Equities": {
        "return": 0.10,
        "volatility": 0.18
    },
    "Bonds": {
        "return": 0.05,
        "volatility": 0.06
    },
    "Gold": {
        "return": 0.07,
        "volatility": 0.15
    },
    "Cash": {
        "return": 0.03,
        "volatility": 0.01
    }
}

PROFILES = {
    "Conservative": {
        "Equities": 20,
        "Bonds": 45,
        "Gold": 20,
        "Cash": 15
    },
    "Moderate": {
        "Equities": 50,
        "Bonds": 25,
        "Gold": 15,
        "Cash": 10
    },
    "Aggressive": {
        "Equities": 75,
        "Bonds": 10,
        "Gold": 10,
        "Cash": 5
    }
}

# Illustrative correlation matrix
CORRELATION = np.array([
    [1.00, 0.10, 0.05, 0.00],
    [0.10, 1.00, 0.10, 0.20],
    [0.05, 0.10, 1.00, 0.00],
    [0.00, 0.20, 0.00, 1.00]
])

# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def calculate_portfolio(profile):
    allocation = PROFILES[profile]

    weights = np.array([
        allocation["Equities"] / 100,
        allocation["Bonds"] / 100,
        allocation["Gold"] / 100,
        allocation["Cash"] / 100
    ])

    returns = np.array([
        ASSETS[a]["return"]
        for a in ASSETS
    ])

    volatilities = np.array([
        ASSETS[a]["volatility"]
        for a in ASSETS
    ])

    expected_return = np.dot(weights, returns)

    covariance = np.outer(
        volatilities, volatilities
    ) * CORRELATION

    portfolio_volatility = np.sqrt(
        weights @ covariance @ weights
    )

    return (
        allocation,
        expected_return,
        portfolio_volatility
    )


def project_investment(
    initial_amount,
    monthly_contribution,
    annual_return,
    years
):
    monthly_rate = annual_return / 12
    total_months = years * 12

    balance = initial_amount
    records = [{
        "Year": 0,
        "Portfolio Value": balance,
        "Total Invested": balance
    }]

    total_invested = initial_amount

    for month in range(1, total_months + 1):
        balance *= (1 + monthly_rate)
        balance += monthly_contribution
        total_invested += monthly_contribution

        if month % 12 == 0:
            records.append({
                "Year": month // 12,
                "Portfolio Value": balance,
                "Total Invested": total_invested
            })

    return pd.DataFrame(records)


def format_money(value, currency):
    return f"{currency} {value:,.2f}"


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.title("⚙️ Investor Profile")

st.sidebar.write(
    "Enter your investment preferences "
    "to generate a portfolio recommendation."
)

currency = st.sidebar.selectbox(
    "Currency",
    ["PKR", "USD", "GBP", "EUR"]
)

investment_amount = st.sidebar.number_input(
    "Initial Investment",
    min_value=100.0,
    value=100000.0,
    step=1000.0
)

monthly_contribution = st.sidebar.number_input(
    "Monthly Contribution",
    min_value=0.0,
    value=10000.0,
    step=1000.0
)

investment_horizon = st.sidebar.slider(
    "Investment Horizon (Years)",
    min_value=1,
    max_value=40,
    value=10
)

risk_profile = st.sidebar.selectbox(
    "Risk Tolerance",
    ["Conservative", "Moderate", "Aggressive"]
)

investment_goal = st.sidebar.selectbox(
    "Primary Investment Goal",
    [
        "Capital Preservation",
        "Regular Growth",
        "Long-Term Wealth Creation",
        "Retirement Planning"
    ]
)

generate = st.sidebar.button(
    "Generate Investment Plan",
    type="primary",
    use_container_width=True
)

# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

st.title("📈 AI Investment Robo Advisor")

st.markdown("""
### Smart Portfolio Allocation & Investment Planning

Build an illustrative investment portfolio using your
investment amount, risk tolerance, and financial goals.
""")

st.info(
    "This application uses predefined portfolio rules and "
    "illustrative financial assumptions. It is a basic "
    "rule-based robo-advisor, not a machine-learning model."
)

# --------------------------------------------------
# CALCULATIONS
# --------------------------------------------------

allocation, expected_return, portfolio_risk = (
    calculate_portfolio(risk_profile)
)

projection = project_investment(
    investment_amount,
    monthly_contribution,
    expected_return,
    investment_horizon
)

final_value = projection.iloc[-1]["Portfolio Value"]
total_invested = projection.iloc[-1]["Total Invested"]
estimated_profit = final_value - total_invested

# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.subheader("Investment Dashboard")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Expected Annual Return",
    f"{expected_return * 100:.2f}%"
)

col2.metric(
    "Estimated Annual Risk",
    f"{portfolio_risk * 100:.2f}%"
)

col3.metric(
    "Total Investment",
    format_money(total_invested, currency)
)

col4.metric(
    "Projected Portfolio Value",
    format_money(final_value, currency)
)

st.divider()

# --------------------------------------------------
# PORTFOLIO ALLOCATION
# --------------------------------------------------

st.subheader("1. Recommended Portfolio Allocation")

allocation_df = pd.DataFrame({
    "Asset Class": list(allocation.keys()),
    "Allocation (%)": list(allocation.values())
})

col1, col2 = st.columns(2)

with col1:
    fig = px.pie(
        allocation_df,
        names="Asset Class",
        values="Allocation (%)",
        hole=0.45,
        title=f"{risk_profile} Portfolio Allocation",
        color_discrete_sequence=[
            "#1f77b4",
            "#ffbb78",
            "#2ca02c",
            "#d62728"
        ]
    )

    fig.update_traces(
        textinfo="label+percent",
        pull=[0.04, 0, 0, 0]
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    allocation_display = allocation_df.copy()

    allocation_display["Investment Amount"] = (
        allocation_display["Allocation (%)"]
        / 100
        * investment_amount
    )

    allocation_display["Investment Amount"] = (
        allocation_display["Investment Amount"]
        .apply(lambda x: format_money(x, currency))
    )

    st.dataframe(
        allocation_display,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Suggested allocation based on the selected risk profile."
    )

# --------------------------------------------------
# ASSET CLASS DETAILS
# --------------------------------------------------

st.subheader("2. Asset Class Recommendations")

asset_details = []

for asset, weight in allocation.items():
    asset_details.append({
        "Asset Class": asset,
        "Allocation (%)": weight,
        "Expected Return (%)":
            ASSETS[asset]["return"] * 100,
        "Annual Volatility (%)":
            ASSETS[asset]["volatility"] * 100,
        "Investment Amount":
            format_money(
                investment_amount * weight / 100,
                currency
            )
    })

asset_df = pd.DataFrame(asset_details)

st.dataframe(
    asset_df,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# INVESTMENT GROWTH PROJECTION
# --------------------------------------------------

st.subheader("3. Investment Growth Projection")

fig_growth = go.Figure()

fig_growth.add_trace(
    go.Scatter(
        x=projection["Year"],
        y=projection["Portfolio Value"],
        mode="lines+markers",
        name="Projected Portfolio Value",
        line=dict(color="#1565C0", width=3)
    )
)

fig_growth.add_trace(
    go.Scatter(
        x=projection["Year"],
        y=projection["Total Invested"],
        mode="lines",
        name="Total Contributions",
        line=dict(
            color="#FF9800",
            width=2,
            dash="dash"
        )
    )
)

fig_growth.update_layout(
    title="Projected Investment Growth",
    xaxis_title="Investment Period (Years)",
    yaxis_title=f"Portfolio Value ({currency})",
    hovermode="x unified",
    template="plotly_white"
)

st.plotly_chart(
    fig_growth,
    use_container_width=True
)

# --------------------------------------------------
# INVESTMENT SUMMARY
# --------------------------------------------------

st.subheader("4. Investment Summary")

summary_col1, summary_col2 = st.columns(2)

with summary_col1:
    st.write("**Investor Profile**")
    st.write(f"- Risk Profile: {risk_profile}")
    st.write(f"- Investment Goal: {investment_goal}")
    st.write(f"- Investment Horizon: {investment_horizon} years")
    st.write(
        f"- Initial Investment: "
        f"{format_money(investment_amount, currency)}"
    )
    st.write(
        f"- Monthly Contribution: "
        f"{format_money(monthly_contribution, currency)}"
    )

with summary_col2:
    st.write("**Projected Financial Outcomes**")
    st.write(
        f"- Expected Annual Return: "
        f"{expected_return * 100:.2f}%"
    )
    st.write(
        f"- Estimated Annual Volatility: "
        f"{portfolio_risk * 100:.2f}%"
    )
    st.write(
        f"- Total Contributions: "
        f"{format_money(total_invested, currency)}"
    )
    st.write(
        f"- Projected Profit: "
        f"{format_money(estimated_profit, currency)}"
    )
    st.write(
        f"- Final Portfolio Value: "
        f"{format_money(final_value, currency)}"
    )

# --------------------------------------------------
# DOWNLOADABLE REPORT
# --------------------------------------------------

st.subheader("5. Download Investment Report")

report = pd.DataFrame({
    "Metric": [
        "Date",
        "Risk Profile",
        "Investment Goal",
        "Investment Horizon",
        "Initial Investment",
        "Monthly Contribution",
        "Expected Annual Return",
        "Estimated Annual Volatility",
        "Total Contributions",
        "Projected Profit",
        "Projected Final Value"
    ],
    "Value": [
        datetime.now().strftime("%Y-%m-%d"),
        risk_profile,
        investment_goal,
        f"{investment_horizon} years",
        investment_amount,
        monthly_contribution,
        f"{expected_return * 100:.2f}%",
        f"{portfolio_risk * 100:.2f}%",
        total_invested,
        estimated_profit,
        final_value
    ]
})

csv_data = report.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Investment Report (CSV)",
    data=csv_data,
    file_name="investment_robo_advisor_report.csv",
    mime="text/csv"
)

# --------------------------------------------------
# DISCLAIMER
# --------------------------------------------------

st.divider()

st.warning("""
**Investment Disclaimer**

This robo-advisor is an educational prototype. Its asset
allocations, expected returns, and volatility assumptions
are illustrative and are not based on live market data.

Actual investment returns may differ significantly.
The projections exclude taxes, fees, inflation, currency
fluctuations, and other investment costs.

This application does not provide personalized regulated
financial advice, guarantee returns, or execute trades.
Consult a qualified financial professional before making
investment decisions.
""")

st.caption(
    "Basic Investment Robo Advisor | "
    "Built with Python, Streamlit, Pandas, NumPy and Plotly"
)

