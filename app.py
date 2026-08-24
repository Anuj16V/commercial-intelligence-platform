import os
import pandas as pd
import streamlit as st


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Commercial Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================================================
# PATHS
# =========================================================

SALES_PATH = "data/raw/sales_data.csv"

TRANSCRIPT_PATH = (
    "data/processed/transcript_insights.csv"
)

RECOMMENDATION_PATH = (
    "data/processed/commercial_recommendations.csv"
)

PRICING_PATH = (
    "data/processed/pricing_scenarios.csv"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 38px;
        font-weight: 750;
        margin-bottom: 0px;
    }

    .subtitle {
        font-size: 16px;
        margin-bottom: 25px;
    }

    .section-title {
        font-size: 25px;
        font-weight: 700;
        margin-top: 30px;
        margin-bottom: 12px;
    }

    .insight-box {
        padding: 18px;
        border-radius: 10px;
        border: 1px solid #d9dce3;
        background-color: #f7f8fa;
        min-height: 130px;
    }

    .insight-title {
        font-size: 14px;
        font-weight: 700;
        margin-bottom: 8px;
    }

    .insight-text {
        font-size: 14px;
        line-height: 1.5;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# LOAD DATA
# =========================================================

@st.cache_data
def load_data():

    sales = pd.read_csv(
        SALES_PATH
    )

    transcripts = pd.read_csv(
        TRANSCRIPT_PATH
    )

    recommendations = pd.read_csv(
        RECOMMENDATION_PATH
    )

    pricing = pd.read_csv(
        PRICING_PATH
    )

    return (
        sales,
        transcripts,
        recommendations,
        pricing,
    )


# =========================================================
# FILE VALIDATION
# =========================================================

required_files = [
    SALES_PATH,
    TRANSCRIPT_PATH,
    RECOMMENDATION_PATH,
    PRICING_PATH,
]

missing_files = [
    file
    for file in required_files
    if not os.path.exists(file)
]

if missing_files:

    st.error(
        "Required project files are missing."
    )

    for file in missing_files:

        st.write(
            f"- `{file}`"
        )

    st.stop()


sales, transcripts, recommendations, pricing = (
    load_data()
)


# =========================================================
# TITLE
# =========================================================

st.markdown(
    '<div class="main-title">'
    'AI-Powered Commercial Intelligence'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="subtitle">'
    'Commercial performance • Customer intelligence • '
    'Pricing decisions • Sales recommendations'
    '</div>',
    unsafe_allow_html=True,
)


# =========================================================
# SIDEBAR
# =========================================================

st.sidebar.title(
    "Analysis Filters"
)

st.sidebar.caption(
    "Use filters to explore the commercial dataset."
)


products = sorted(
    sales["product"]
    .dropna()
    .unique()
)

regions = sorted(
    sales["region"]
    .dropna()
    .unique()
)

segments = sorted(
    sales["customer_segment"]
    .dropna()
    .unique()
)


selected_products = st.sidebar.multiselect(
    "Product",
    products,
    default=products,
)


selected_regions = st.sidebar.multiselect(
    "Region",
    regions,
    default=regions,
)


selected_segments = st.sidebar.multiselect(
    "Customer Segment",
    segments,
    default=segments,
)


# =========================================================
# FILTER DATA
# =========================================================

filtered_sales = sales[
    sales["product"].isin(
        selected_products
    )
    &
    sales["region"].isin(
        selected_regions
    )
    &
    sales["customer_segment"].isin(
        selected_segments
    )
].copy()


# =========================================================
# EXECUTIVE KPI CALCULATIONS
# =========================================================

total_opportunities = len(
    filtered_sales
)

won_deals = int(
    filtered_sales["won"].sum()
)

revenue = (
    filtered_sales["revenue"]
    .sum()
)

profit = (
    filtered_sales["profit"]
    .sum()
)


# ---------------------------------------------------------
# BUSINESS-CORRECT PIPELINE
# ---------------------------------------------------------

open_stages = [
    "Qualified",
    "Proposal",
    "Negotiation",
]

open_pipeline = (
    filtered_sales[
        filtered_sales["deal_stage"].isin(
            open_stages
        )
    ]["deal_size"]
    .sum()
)


win_rate = (
    won_deals
    /
    total_opportunities
    if total_opportunities > 0
    else 0
)


profit_margin = (
    profit
    /
    revenue
    if revenue > 0
    else 0
)


# =========================================================
# EXECUTIVE OVERVIEW
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Executive Overview'
    '</div>',
    unsafe_allow_html=True,
)


c1, c2, c3, c4, c5 = st.columns(5)


with c1:

    st.metric(
        "Opportunities",
        f"{total_opportunities:,}",
    )


with c2:

    st.metric(
        "Open Pipeline",
        f"${open_pipeline:,.0f}",
    )


with c3:

    st.metric(
        "Revenue",
        f"${revenue:,.0f}",
    )


with c4:

    st.metric(
        "Win Rate",
        f"{win_rate:.1%}",
    )


with c5:

    st.metric(
        "Profit Margin",
        f"{profit_margin:.1%}",
    )


st.caption(
    "Open Pipeline includes Qualified, Proposal and Negotiation opportunities."
)


# =========================================================
# CUSTOMER SEGMENT ANALYSIS
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Customer Segment Analysis'
    '</div>',
    unsafe_allow_html=True,
)


segment_analysis = (
    filtered_sales
    .groupby("customer_segment")
    .agg(
        opportunities=(
            "customer_id",
            "count",
        ),

        won_deals=(
            "won",
            "sum",
        ),

        revenue=(
            "revenue",
            "sum",
        ),

        profit=(
            "profit",
            "sum",
        ),

        avg_deal_size=(
            "deal_size",
            "mean",
        ),

        avg_discount=(
            "discount_pct",
            "mean",
        ),
    )
    .reset_index()
)


segment_analysis["win_rate"] = (
    segment_analysis["won_deals"]
    /
    segment_analysis["opportunities"]
)


segment_analysis["profit_margin"] = (
    segment_analysis["profit"]
    /
    segment_analysis["revenue"]
)


c1, c2 = st.columns(2)


with c1:

    st.subheader(
        "Revenue by Segment"
    )

    st.bar_chart(
        segment_analysis.set_index(
            "customer_segment"
        )["revenue"]
    )


with c2:

    st.subheader(
        "Win Rate by Segment"
    )

    st.bar_chart(
        segment_analysis.set_index(
            "customer_segment"
        )["win_rate"]
    )


st.dataframe(
    segment_analysis[
        [
            "customer_segment",
            "opportunities",
            "won_deals",
            "revenue",
            "profit",
            "win_rate",
            "profit_margin",
            "avg_discount",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)


# =========================================================
# SALES FUNNEL
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Sales Funnel'
    '</div>',
    unsafe_allow_html=True,
)


funnel_order = [
    "Qualified",
    "Proposal",
    "Negotiation",
    "Closed Won",
    "Closed Lost",
]


funnel = (
    filtered_sales[
        filtered_sales["deal_stage"].isin(
            funnel_order
        )
    ]
    .groupby("deal_stage")
    .size()
    .reindex(
        funnel_order,
        fill_value=0,
    )
)


c1, c2 = st.columns(
    [1.4, 1]
)


with c1:

    st.bar_chart(
        funnel
    )


with c2:

    funnel_table = pd.DataFrame(
        {
            "Stage": funnel.index,
            "Opportunities": funnel.values,
        }
    )

    st.dataframe(
        funnel_table,
        use_container_width=True,
        hide_index=True,
    )


# =========================================================
# PRICING DIAGNOSTICS
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Pricing Diagnostics'
    '</div>',
    unsafe_allow_html=True,
)


pricing_filtered = pricing[
    pricing["product"].isin(
        selected_products
    )
].copy()


if len(pricing_filtered) > 0:

    c1, c2 = st.columns(2)


    with c1:

        st.subheader(
            "Discount vs Win Rate"
        )

        win_chart = (
            pricing_filtered
            .groupby("discount")
            ["estimated_win_rate"]
            .mean()
        )

        st.line_chart(
            win_chart
        )


    with c2:

        st.subheader(
            "Discount vs Expected Profit"
        )

        profit_chart = (
            pricing_filtered
            .groupby("discount")
            ["estimated_profit"]
            .mean()
        )

        st.line_chart(
            profit_chart
        )


st.info(
    "Business trade-off: higher discounting can improve "
    "conversion, but may reduce profitability."
)


# =========================================================
# WHAT-IF PRICING SIMULATOR
# =========================================================

st.markdown(
    '<div class="section-title">'
    'What-If Pricing Simulator'
    '</div>',
    unsafe_allow_html=True,
)


sim_product = st.selectbox(
    "Select Product",
    products,
)


sim_discount = st.slider(
    "Scenario Discount",
    min_value=0,
    max_value=30,
    value=10,
    step=5,
)


scenario = pricing[
    (
        pricing["product"]
        == sim_product
    )
    &
    (
        (
            pricing["discount"]
            -
            sim_discount / 100
        )
        .abs()
        < 0.001
    )
]


if len(scenario) > 0:

    row = scenario.iloc[0]


    c1, c2, c3, c4 = st.columns(4)


    with c1:

        st.metric(
            "Estimated Win Rate",
            f"{row['estimated_win_rate']:.1%}",
        )


    with c2:

        st.metric(
            "Estimated Revenue",
            f"${row['estimated_revenue']:,.0f}",
        )


    with c3:

        st.metric(
            "Estimated Profit",
            f"${row['estimated_profit']:,.0f}",
        )


    with c4:

        st.metric(
            "Estimated Margin",
            f"{row['estimated_profit_margin']:.1%}",
        )


    st.caption(
        "Scenario estimates are based on historical "
        "discount-response patterns."
    )


# =========================================================
# NLP INTELLIGENCE
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Customer Conversation Intelligence'
    '</div>',
    unsafe_allow_html=True,
)


c1, c2, c3 = st.columns(3)


with c1:

    st.subheader(
        "Buying Intent"
    )

    intent_counts = (
        transcripts[
            "buying_intent_predicted"
        ]
        .value_counts()
    )

    st.bar_chart(
        intent_counts
    )


with c2:

    st.subheader(
        "Sentiment"
    )

    sentiment_counts = (
        transcripts[
            "sentiment"
        ]
        .value_counts()
    )

    st.bar_chart(
        sentiment_counts
    )


with c3:

    st.subheader(
        "Top Objections"
    )

    objection_counts = (
        transcripts[
            "objection"
        ]
        .value_counts()
        .head(7)
    )

    st.bar_chart(
        objection_counts
    )


# =========================================================
# RECOMMENDATION ENGINE
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Commercial Recommendations'
    '</div>',
    unsafe_allow_html=True,
)


recommendation_view = recommendations[
    recommendations["product"].isin(
        selected_products
    )
    &
    recommendations["region"].isin(
        selected_regions
    )
    &
    recommendations["customer_segment"].isin(
        selected_segments
    )
].copy()


# ---------------------------------------------------------
# PRIORITY SCORE
# ---------------------------------------------------------

def calculate_priority(row):

    score = 0

    if (
        str(
            row["buying_intent_predicted"]
        )
        == "High"
    ):

        score += 3

    if (
        float(
            row["revenue"]
        )
        >= 50000
    ):

        score += 2

    if (
        float(
            row["profit_margin"]
        )
        < 0.35
    ):

        score += 2

    if (
        "Pricing"
        in str(row["objection"])
    ):

        score += 1

    if (
        "Competition"
        in str(row["objection"])
    ):

        score += 1

    return score


recommendation_view[
    "priority_score"
] = recommendation_view.apply(
    calculate_priority,
    axis=1,
)


recommendation_view[
    "priority"
] = pd.cut(
    recommendation_view[
        "priority_score"
    ],
    bins=[
        -1,
        2,
        4,
        10,
    ],
    labels=[
        "Normal",
        "High",
        "Critical",
    ],
)


priority_counts = (
    recommendation_view[
        "priority"
    ]
    .value_counts()
)


c1, c2, c3 = st.columns(3)


with c1:

    st.metric(
        "Critical",
        int(
            priority_counts.get(
                "Critical",
                0
            )
        ),
    )


with c2:

    st.metric(
        "High",
        int(
            priority_counts.get(
                "High",
                0
            )
        ),
    )


with c3:

    st.metric(
        "Normal",
        int(
            priority_counts.get(
                "Normal",
                0
            )
        ),
    )


st.subheader(
    "Priority Opportunities"
)


priority_view = (
    recommendation_view
    .sort_values(
        [
            "priority_score",
            "revenue",
        ],
        ascending=[
            False,
            False,
        ],
    )
)


st.dataframe(
    priority_view[
        [
            "opportunity_id",
            "customer_id",
            "product",
            "revenue",
            "profit_margin",
            "objection",
            "competitor_detected",
            "buying_intent_predicted",
            "priority",
            "recommendation",
        ]
    ]
    .head(20),
    use_container_width=True,
    hide_index=True,
)


# =========================================================
# AUTOMATIC BUSINESS INSIGHTS
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Key Business Insights'
    '</div>',
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# TOP PRODUCT
# ---------------------------------------------------------

product_revenue = (
    filtered_sales
    .groupby("product")[
        "revenue"
    ]
    .sum()
)


if len(product_revenue) > 0:

    top_product = (
        product_revenue.idxmax()
    )

    top_product_value = (
        product_revenue.max()
    )

else:

    top_product = "N/A"

    top_product_value = 0


# ---------------------------------------------------------
# TOP REGION
# ---------------------------------------------------------

region_revenue = (
    filtered_sales
    .groupby("region")[
        "revenue"
    ]
    .sum()
)


if len(region_revenue) > 0:

    top_region = (
        region_revenue.idxmax()
    )

else:

    top_region = "N/A"


# ---------------------------------------------------------
# TOP OBJECTION
# ---------------------------------------------------------

objection_counts = (
    transcripts[
        "objection"
    ]
    .value_counts()
)


if len(objection_counts) > 0:

    top_objection = (
        objection_counts.idxmax()
    )

    top_objection_count = (
        objection_counts.max()
    )

else:

    top_objection = "N/A"

    top_objection_count = 0


# ---------------------------------------------------------
# BEST SEGMENT BY WIN RATE
# ---------------------------------------------------------

if len(segment_analysis) > 0:

    best_segment_row = (
        segment_analysis
        .sort_values(
            "win_rate",
            ascending=False,
        )
        .iloc[0]
    )

    best_segment = (
        best_segment_row[
            "customer_segment"
        ]
    )

    best_segment_win_rate = (
        best_segment_row[
            "win_rate"
        ]
    )

else:

    best_segment = "N/A"

    best_segment_win_rate = 0


# ---------------------------------------------------------
# INSIGHT CARDS
# ---------------------------------------------------------

c1, c2, c3, c4 = st.columns(4)


with c1:

    st.markdown(
        f"""
        <div class="insight-box">
            <div class="insight-title">
                Top Revenue Product
            </div>
            <div class="insight-text">
                <b>{top_product}</b><br>
                ${top_product_value:,.0f}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


with c2:

    st.markdown(
        f"""
        <div class="insight-box">
            <div class="insight-title">
                Strongest Region
            </div>
            <div class="insight-text">
                <b>{top_region}</b><br>
                Highest revenue contribution
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


with c3:

    st.markdown(
        f"""
        <div class="insight-box">
            <div class="insight-title">
                Most Common Objection
            </div>
            <div class="insight-text">
                <b>{top_objection}</b><br>
                {top_objection_count:,} mentions
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


with c4:

    st.markdown(
        f"""
        <div class="insight-box">
            <div class="insight-title">
                Highest-Conversion Segment
            </div>
            <div class="insight-text">
                <b>{best_segment}</b><br>
                {best_segment_win_rate:.1%} win rate
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# =========================================================
# BUSINESS INTERPRETATION
# =========================================================

st.markdown(
    '<div class="section-title">'
    'Decision Summary'
    '</div>',
    unsafe_allow_html=True,
)


summary_points = [
    (
        f"{top_product} is the leading revenue-generating "
        f"product in the selected data."
    ),

    (
        f"{top_region} is the strongest region by "
        f"revenue contribution."
    ),

    (
        f"{top_objection} is the most frequently detected "
        f"customer objection."
    ),

    (
        f"{best_segment} has the highest observed "
        f"win rate among the selected segments."
    ),

    (
        "Pricing decisions should balance conversion "
        "improvement against profit-margin dilution."
    ),
]


for point in summary_points:

    st.markdown(
        f"- {point}"
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "AI-Powered Commercial Intelligence Platform "
    "• Decision-support prototype"
)