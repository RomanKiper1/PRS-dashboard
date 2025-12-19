"""
Avanza Bank Financial Dashboard
Streamlit Cloud Deployment Version
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os

# Page config
st.set_page_config(
    page_title="Financial Analysis - Avanza Bank",
    page_icon="chart_with_upwards_trend",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS matching report style
st.markdown("""
<style>
    .main { background-color: #f0f2f5; }
    .main-header {
        background: linear-gradient(135deg, #1a365d 0%, #2d5a87 100%);
        color: white;
        padding: 30px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
    .main-header h1 { margin: 0; font-size: 28px; }
    .main-header p { margin: 10px 0 0; opacity: 0.9; }
    .section {
        background: white;
        border-radius: 10px;
        padding: 25px;
        margin-bottom: 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
    }
    .section h2 {
        color: #1a365d;
        margin-top: 0;
        padding-bottom: 10px;
        border-bottom: 2px solid #e2e8f0;
        font-size: 18px;
    }
    .parent-section { background: #fffbeb !important; }
    .parent-section h2 { color: #92400e !important; border-color: #fcd34d !important; }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    """Load data from CSV file."""
    # Try multiple paths for compatibility
    paths = [
        "data_Avanza_Bank.csv",
        "reports/data_Avanza_Bank.csv",
        os.path.join(os.path.dirname(__file__), "data_Avanza_Bank.csv")
    ]
    
    for path in paths:
        if os.path.exists(path):
            return pd.read_csv(path)
    
    return None


def format_number(x, is_ratio=False):
    """Format numbers for display."""
    if pd.isna(x):
        return "—"
    if is_ratio or abs(x) < 1:
        return f"{x:.4f}"
    elif abs(x) >= 1000:
        return f"{x:,.0f}"
    else:
        return f"{x:.2f}"


# Metric categories
CATEGORIES = {
    "Balance Sheet - Assets": [
        "Cash and Cash Equivalents", "Balances with Central Banks", "Treasury Bills",
        "Lending to Credit Institutions", "Lending to the Public", "Bonds",
        "Shares and participations", "Insurance Assets", "Total Assets"
    ],
    "Balance Sheet - Liabilities": [
        "Deposits from the Public", "Insurance Liabilities", "Lease Liabilities",
        "Other Liabilities", "Total Liabilities"
    ],
    "Balance Sheet - Equity": [
        "Share Capital", "Retained Earnings", "Equity", "Total Liabilities and Equity"
    ],
    "Market Value Metrics": [
        "Share Price", "Shares Outstanding", "Market Value of Equity",
        "Market-to-Book (P/B)", "Enterprise Value", "Net Debt"
    ],
    "Income Statement": [
        "Commission Income", "Interest Income", "Operating Income",
        "Operating Profit (EBIT)", "Tax on Profit for the Year", "Net Income"
    ],
    "Earnings Per Share": [
        "EPS Basic", "EPS Diluted", "Price-Earnings ratio (P/E)"
    ],
    "Statement of Cash Flows": [
        "Cash Flow from Operating Activities", "Cash Flow from Investing Activities",
        "Cash Flow from Financing Activities", "Free Cash Flow"
    ],
    "Profitability Ratios": [
        "Operating Margin", "Net Profit Margin", "Return on Equity", "Return on Assets"
    ],
    "Leverage Ratios": [
        "Debt-Equity Ratio (Book)", "Debt-to-Capital Ratio", "Equity Multiplier (Book)"
    ],
    "Valuation Ratios": [
        "Price-Earnings ratio (P/E)", "Market-to-Book (P/B)", "EV/Sales"
    ],
    "Parent Company": [
        "Parent Net Income", "Parent Total Assets", "Parent Equity"
    ]
}

PERIOD_ORDER = ["Annual 2024", "Q1 2025", "H1 2025", "9M 2025"]


def create_chart(df, metric_name, periods):
    """Create a bar chart for a metric."""
    metric_row = df[df['Metric'] == metric_name]
    if metric_row.empty:
        return None
    
    values = []
    labels = []
    for p in periods:
        if p in metric_row.columns:
            val = metric_row[p].values[0]
            if pd.notna(val):
                values.append(val)
                labels.append(p.replace(" 2025", "'25").replace(" 2024", "'24"))
    
    if len(values) < 2:
        return None
    
    colors = ['#3498db']
    for i in range(1, len(values)):
        if values[i] > values[i-1]:
            colors.append('#27ae60')
        elif values[i] < values[i-1]:
            colors.append('#e74c3c')
        else:
            colors.append('#3498db')
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=labels, y=values,
        marker_color=colors,
        text=[f"{v:,.0f}" if abs(v) >= 1 else f"{v:.2%}" for v in values],
        textposition='outside'
    ))
    
    fig.add_trace(go.Scatter(
        x=labels, y=values,
        mode='lines+markers',
        line=dict(color='#2c3e50', width=2),
        marker=dict(size=8, color='#2c3e50'),
        showlegend=False
    ))
    
    fig.update_layout(
        title=dict(text=metric_name, font=dict(size=14, color='#1a365d')),
        showlegend=False,
        height=300,
        margin=dict(l=40, r=40, t=50, b=40),
        plot_bgcolor='white',
        paper_bgcolor='white',
        yaxis=dict(gridcolor='#e2e8f0')
    )
    
    return fig


def main():
    df = load_data()
    
    if df is None:
        st.error("Data file not found. Please ensure 'data_Avanza_Bank.csv' is present.")
        st.info("This dashboard displays financial analysis of Avanza Bank Holding AB.")
        st.stop()
    
    available_periods = [p for p in PERIOD_ORDER if p in df.columns]
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>Financial Analysis: Avanza Bank</h1>
        <p>Periods: Annual 2024, Q1 2025, H1 2025, 9M 2025</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.markdown("## Contents")
    sections = list(CATEGORIES.keys())
    selected_section = st.sidebar.radio("Select Section", sections, label_visibility="collapsed")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Options")
    show_charts = st.sidebar.checkbox("Show Charts", value=True)
    show_all_data = st.sidebar.checkbox("Show All Data", value=False)
    
    # Main content
    if show_all_data:
        st.markdown('<div class="section">', unsafe_allow_html=True)
        st.markdown("## Complete Dataset")
        
        search = st.text_input("Search metrics", placeholder="Type to filter...")
        if search:
            filtered = df[df['Metric'].str.contains(search, case=False, na=False)]
        else:
            filtered = df
        
        display_df = filtered.copy()
        for col in available_periods:
            display_df[col] = display_df[col].apply(lambda x: format_number(x))
        
        st.dataframe(display_df, use_container_width=True, hide_index=True, height=600)
        st.markdown('</div>', unsafe_allow_html=True)
    
    else:
        metrics_list = CATEGORIES.get(selected_section, [])
        filtered_df = df[df['Metric'].isin(metrics_list)]
        
        section_class = "parent-section" if "Parent" in selected_section else "section"
        st.markdown(f'<div class="{section_class}">', unsafe_allow_html=True)
        
        unit = ""
        if "Balance Sheet" in selected_section or "Cash Flow" in selected_section or "Income" in selected_section:
            unit = " (MSEK)"
        elif "EPS" in selected_section or "Share" in selected_section:
            unit = " (SEK)"
        
        st.markdown(f"## {selected_section}{unit}")
        
        if not filtered_df.empty:
            display_df = filtered_df[['Metric'] + available_periods].copy()
            is_ratio = "Ratio" in selected_section or "Margin" in selected_section
            
            for col in available_periods:
                display_df[col] = display_df[col].apply(lambda x: format_number(x, is_ratio))
            
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        else:
            st.info("No data available")
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        if show_charts and not filtered_df.empty:
            st.markdown('<div class="section">', unsafe_allow_html=True)
            st.markdown("## Trend Charts")
            
            chart_metrics = [m for m in metrics_list if m in df['Metric'].values][:6]
            
            if chart_metrics:
                cols = st.columns(2)
                for i, metric in enumerate(chart_metrics):
                    with cols[i % 2]:
                        fig = create_chart(df, metric, available_periods)
                        if fig:
                            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #718096; font-size: 12px;'>"
        "Data parsed from Avanza Bank quarterly and annual reports</p>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
