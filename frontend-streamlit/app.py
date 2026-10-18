import streamlit as st
import plotly.express as px
from mock_data import get_mock_bills

CURRENCY = "DZD"  

# --- Page setup (must be the first Streamlit command) ---
st.set_page_config(page_title="Bill Insight", page_icon="", layout="wide")

# --- Custom styling: turns the plain metrics into cards ---
st.markdown("""
<style>
[data-testid="stMetric"] {
    background-color: rgba(128, 128, 128, 0.08);
    border: 3px solid rgba(100, 149, 237, 0.2);
    border-radius: 16px;
    padding: 16px 20px;
}
</style>
""", unsafe_allow_html=True)


def show_dashboard():
    df = get_mock_bills()
    latest = df.iloc[-1]       # last row = most recent bill
    previous = df.iloc[-2]     # the row before it

    st.title(" Your Electricity Dashboard")
    st.caption("Demo data for now. Real bills will come from the backend later.")

    # Three cards side by side
    col1, col2, col3 = st.columns(3)
    col1.metric(
        "Last bill",
        f"{CURRENCY}{latest['amount']:.2f}",
        f"{latest['amount'] - previous['amount']:+.2f}",
        delta_color="inverse",
    )
    col2.metric(
        "Consumption",
        f"{latest['kwh']:.0f} kWh",
        f"{latest['kwh'] - previous['kwh']:+.0f} kWh",
        delta_color="inverse",
    )
    col3.metric("Cost per kWh", f"{CURRENCY}{latest['cost_per_kwh']:.3f}")

    st.divider()

    # Two charts side by side
    left, right = st.columns(2)

    fig_kwh = px.bar(df, x="month", y="kwh", title="Monthly consumption (kWh)")
    left.plotly_chart(fig_kwh, width="stretch")

    fig_cost = px.line(df, x="month", y="amount", markers=True, title="Monthly cost")
    right.plotly_chart(fig_cost, width="stretch")


def show_placeholder(title: str):
    st.title(title)
    st.info("Coming in the next steps.")


def main():
    st.sidebar.title("⚡ Bill Insight")
    page = st.sidebar.radio(
        "Navigate",
        ["Dashboard", "Upload a bill", "Insights", "Ask the assistant"],
    )

    if page == "Dashboard":
        show_dashboard()
    else:
        show_placeholder(page)


main()