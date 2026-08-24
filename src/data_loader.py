import os
import numpy as np
import pandas as pd


def sigmoid(x):
    """Convert score into probability between 0 and 1."""
    return 1 / (1 + np.exp(-x))


def generate_sales_data(
    n_opportunities=10000,
    n_customers=3000,
    seed=42
):

    np.random.seed(seed)

    # ==========================================
    # BUSINESS CATEGORIES
    # ==========================================

    segments = [
        "Enterprise",
        "Mid-Market",
        "SMB",
        "Startup"
    ]

    industries = [
        "Finance",
        "Healthcare",
        "Retail",
        "Technology",
        "Manufacturing"
    ]

    regions = [
        "North",
        "South",
        "East",
        "West"
    ]

    products = [
        "Platform Pro",
        "Analytics Suite",
        "Cloud Connect",
        "AI Assist"
    ]

    lead_sources = [
        "Organic",
        "Referral",
        "LinkedIn",
        "Partner",
        "Outbound"
    ]

    competitors = [
        "Competitor A",
        "Competitor B",
        "Competitor C",
        "None"
    ]

    # ==========================================
    # CREATE CUSTOMER MASTER DATA
    # ==========================================

    customer_ids = [
        f"CUST-{i:05d}"
        for i in range(1, n_customers + 1)
    ]

    customers = pd.DataFrame({

        "customer_id": customer_ids,

        "customer_segment": np.random.choice(
            segments,
            n_customers,
            p=[0.18, 0.27, 0.40, 0.15]
        ),

        "industry": np.random.choice(
            industries,
            n_customers
        ),

        "region": np.random.choice(
            regions,
            n_customers
        ),

        "customer_age_months": np.random.randint(
            1,
            72,
            n_customers
        ),

        "monthly_usage": np.random.randint(
            50,
            1000,
            n_customers
        ),

        "support_tickets": np.random.poisson(
            4,
            n_customers
        )
    })

    # ==========================================
    # GENERATE OPPORTUNITIES
    # ==========================================

    # Some customers generate more opportunities
    # than others.

    customer_weights = np.random.gamma(
        shape=1.5,
        scale=1.0,
        size=n_customers
    )

    customer_weights = (
        customer_weights
        / customer_weights.sum()
    )

    opportunity_customer_ids = np.random.choice(
        customer_ids,
        size=n_opportunities,
        p=customer_weights
    )

    df = pd.DataFrame({
        "customer_id": opportunity_customer_ids
    })

    # Merge customer characteristics
    df = df.merge(
        customers,
        on="customer_id",
        how="left"
    )

    # ==========================================
    # OPPORTUNITY-LEVEL VARIABLES
    # ==========================================

    df["product"] = np.random.choice(
        products,
        n_opportunities
    )

    df["sales_rep"] = np.random.choice(
        [
            f"Rep-{i:02d}"
            for i in range(1, 21)
        ],
        n_opportunities
    )

    df["lead_source"] = np.random.choice(
        lead_sources,
        n_opportunities,
        p=[
            0.20,
            0.20,
            0.15,
            0.20,
            0.25
        ]
    )

    df["competitor"] = np.random.choice(
        competitors,
        n_opportunities,
        p=[
            0.25,
            0.25,
            0.20,
            0.30
        ]
    )

    df["discount_pct"] = np.random.uniform(
        0.02,
        0.30,
        n_opportunities
    )

    # ==========================================
    # DEAL SIZE
    # ==========================================

    segment_deal_size = {

        "Enterprise": 90000,

        "Mid-Market": 50000,

        "SMB": 22000,

        "Startup": 15000
    }

    df["deal_size"] = (

        df["customer_segment"]
        .map(segment_deal_size)

        *

        np.random.lognormal(
            mean=0,
            sigma=0.45,
            size=n_opportunities
        )
    )

    # Highly engaged customers tend to have
    # somewhat larger opportunities.

    usage_multiplier = (
        0.90
        +
        (df["monthly_usage"] / 1000) * 0.20
    )

    df["deal_size"] = (
        df["deal_size"]
        * usage_multiplier
    ).round(2)

    df["list_price"] = df["deal_size"]

    # ==========================================
    # SALES CYCLE
    # ==========================================

    segment_cycle = {

        "Enterprise": 75,

        "Mid-Market": 50,

        "SMB": 30,

        "Startup": 25
    }

    df["sales_cycle_days"] = (

        df["customer_segment"]
        .map(segment_cycle)

        +

        np.random.normal(
            0,
            12,
            n_opportunities
        )
    )

    df["sales_cycle_days"] = (

        df["sales_cycle_days"]
        .clip(7, 150)
        .round()
        .astype(int)
    )

    # ==========================================
    # WIN PROBABILITY
    # ==========================================

    win_score = np.full(
        n_opportunities,
        -0.9
    )

    # ------------------------------------------
    # CUSTOMER SEGMENT EFFECT
    # ------------------------------------------

    win_score += np.where(
        df["customer_segment"] == "Enterprise",
        0.35,
        0
    )

    win_score += np.where(
        df["customer_segment"] == "Mid-Market",
        0.15,
        0
    )

    win_score += np.where(
        df["customer_segment"] == "Startup",
        -0.10,
        0
    )

    # ------------------------------------------
    # PRODUCT EFFECT
    # ------------------------------------------

    win_score += np.where(
        df["product"] == "Analytics Suite",
        0.35,
        0
    )

    win_score += np.where(
        df["product"] == "Platform Pro",
        0.10,
        0
    )

    win_score += np.where(
        df["product"] == "AI Assist",
        -0.20,
        0
    )

    # ------------------------------------------
    # LEAD SOURCE EFFECT
    # ------------------------------------------

    win_score += np.where(
        df["lead_source"] == "Referral",
        0.40,
        0
    )

    win_score += np.where(
        df["lead_source"] == "Partner",
        0.20,
        0
    )

    win_score += np.where(
        df["lead_source"] == "Outbound",
        -0.20,
        0
    )

    # ------------------------------------------
    # COMPETITOR EFFECT
    # ------------------------------------------

    win_score += np.where(
        df["competitor"] == "None",
        0.35,
        0
    )

    win_score += np.where(
        df["competitor"] == "Competitor A",
        -0.15,
        0
    )

    win_score += np.where(
        df["competitor"] == "Competitor B",
        -0.25,
        0
    )

    win_score += np.where(
        df["competitor"] == "Competitor C",
        -0.10,
        0
    )

    # ------------------------------------------
    # DISCOUNT EFFECT
    # ------------------------------------------

    # Higher discount increases probability
    # of winning.

    win_score += (
        df["discount_pct"] * 3.5
    )

    # ------------------------------------------
    # CUSTOMER ENGAGEMENT EFFECT
    # ------------------------------------------

    win_score += (
        df["monthly_usage"] / 1000
    ) * 0.25

    # More support tickets slightly reduce
    # probability.

    win_score -= (
        df["support_tickets"] * 0.015
    )

    # Longer sales cycle slightly reduces
    # probability.

    win_score -= (
        df["sales_cycle_days"] * 0.003
    )

    # ------------------------------------------
    # CONVERT SCORE → PROBABILITY
    # ------------------------------------------

    win_probability = sigmoid(
        win_score
    )

    # ------------------------------------------
    # ACTUAL OUTCOME
    # ------------------------------------------

    df["won"] = (

        np.random.random(
            n_opportunities
        )

        <

        win_probability

    ).astype(int)

    # ==========================================
    # DEAL STAGE
    # ==========================================

    stages = []

    for won in df["won"]:

        if won == 1:

            stages.append(
                "Closed Won"
            )

        else:

            stage = np.random.choice(

                [
                    "Qualified",
                    "Proposal",
                    "Negotiation",
                    "Closed Lost"
                ],

                p=[
                    0.25,
                    0.30,
                    0.20,
                    0.25
                ]
            )

            stages.append(stage)

    df["deal_stage"] = stages

    # ==========================================
    # PRICING
    # ==========================================

    df["final_price"] = (

        df["list_price"]

        *

        (1 - df["discount_pct"])

    ).round(2)

    # ==========================================
    # COST STRUCTURE
    # ==========================================

    product_cost_ratio = {

        "Platform Pro": 0.48,

        "Analytics Suite": 0.40,

        "Cloud Connect": 0.44,

        "AI Assist": 0.55
    }

    cost_ratio = (

        df["product"]
        .map(product_cost_ratio)
    )

    # Enterprise complexity

    cost_ratio += np.where(

        df["customer_segment"]
        == "Enterprise",

        0.03,

        0
    )

    # ==========================================
    # REALIZED REVENUE
    # ==========================================

    df["revenue"] = np.where(

        df["won"] == 1,

        df["final_price"],

        0
    )

    # ==========================================
    # REALIZED COST
    # ==========================================

    # Cost is based on original list price.
    # Therefore discounting directly affects
    # profitability.

    df["cost"] = np.where(

        df["won"] == 1,

        df["list_price"] * cost_ratio,

        0
    )

    df["cost"] = (
        df["cost"]
        .round(2)
    )

    # ==========================================
    # PROFIT
    # ==========================================

    df["profit"] = (

        df["revenue"]

        -

        df["cost"]

    ).round(2)

    # ==========================================
    # PROFIT MARGIN
    # ==========================================

    df["profit_margin"] = np.where(

        df["revenue"] > 0,

        df["profit"] / df["revenue"],

        0
    )

    df["profit_margin"] = (
        df["profit_margin"]
        .round(3)
    )

    return df


# ==============================================
# MAIN
# ==============================================

if __name__ == "__main__":

    df = generate_sales_data()

    os.makedirs(
        "data/raw",
        exist_ok=True
    )

    output_path = (
        "data/raw/sales_data.csv"
    )

    df.to_csv(
        output_path,
        index=False
    )

    print(
        "Customer-level synthetic dataset generated successfully!"
    )

    print(
        f"Opportunities: {len(df):,}"
    )

    print(
        f"Unique Customers: "
        f"{df['customer_id'].nunique():,}"
    )

    print(
        f"Columns: {len(df.columns)}"
    )

    print(
        f"Won Deals: {df['won'].sum():,}"
    )

    print(
        f"Win Rate: {df['won'].mean():.2%}"
    )

    print(
        f"Revenue: "
        f"${df['revenue'].sum():,.2f}"
    )

    print(
        f"Profit: "
        f"${df['profit'].sum():,.2f}"
    )

    print(
        f"Profit Margin: "
        f"{df['profit'].sum() / df['revenue'].sum():.2%}"
    )

    print(
        "\nAverage Opportunities per Customer: "
        f"{len(df) / df['customer_id'].nunique():.2f}"
    )

    print("\nPreview:")

    print(
        df.head()
    )