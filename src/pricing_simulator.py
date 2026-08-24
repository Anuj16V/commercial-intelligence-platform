import os
import numpy as np
import pandas as pd


# ==========================================
# CONFIGURATION
# ==========================================

INPUT_PATH = "data/raw/sales_data.csv"

OUTPUT_PATH = (
    "data/processed/"
    "pricing_scenarios.csv"
)


# ==========================================
# LOAD DATA
# ==========================================

def load_sales_data():

    df = pd.read_csv(
        INPUT_PATH
    )

    required_columns = [
        "product",
        "list_price",
        "discount_pct",
        "won",
        "revenue",
        "profit",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    return df


# ==========================================
# PREPARE HISTORICAL PRICING DATA
# ==========================================

def prepare_pricing_data(df):

    data = df.copy()

    data["discount_pct"] = (
        pd.to_numeric(
            data["discount_pct"],
            errors="coerce"
        )
        .fillna(0)
    )

    data["list_price"] = (
        pd.to_numeric(
            data["list_price"],
            errors="coerce"
        )
        .fillna(0)
    )

    data["won"] = (
        pd.to_numeric(
            data["won"],
            errors="coerce"
        )
        .fillna(0)
    )

    data["revenue"] = (
        pd.to_numeric(
            data["revenue"],
            errors="coerce"
        )
        .fillna(0)
    )

    data["profit"] = (
        pd.to_numeric(
            data["profit"],
            errors="coerce"
        )
        .fillna(0)
    )

    return data


# ==========================================
# DISCOUNT BAND
# ==========================================

def get_discount_band(discount):

    discount = float(
        discount
    )

    if discount < 0.05:
        return "0-5%"

    if discount < 0.10:
        return "5-10%"

    if discount < 0.15:
        return "10-15%"

    if discount < 0.20:
        return "15-20%"

    if discount < 0.25:
        return "20-25%"

    return "25-30%"


# ==========================================
# HISTORICAL DISCOUNT ANALYSIS
# ==========================================

def build_discount_analysis(
    df
):

    bands = [
        (0.00, 0.05, "0-5%"),
        (0.05, 0.10, "5-10%"),
        (0.10, 0.15, "10-15%"),
        (0.15, 0.20, "15-20%"),
        (0.20, 0.25, "20-25%"),
        (0.25, 0.30, "25-30%"),
    ]

    results = []

    for lower, upper, label in bands:

        band = df[
            (
                df["discount_pct"]
                >= lower
            )
            &
            (
                df["discount_pct"]
                < upper
            )
        ]

        opportunities = len(
            band
        )

        if opportunities == 0:

            continue

        won_deals = int(
            band["won"].sum()
        )

        revenue = (
            band["revenue"].sum()
        )

        profit = (
            band["profit"].sum()
        )

        win_rate = (
            won_deals
            /
            opportunities
        )

        avg_list_price = (
            band["list_price"].mean()
        )

        avg_deal_size = (
            band.loc[
                band["won"] == 1,
                "revenue"
            ].mean()
        )

        if pd.isna(
            avg_deal_size
        ):

            avg_deal_size = 0

        profit_margin = (
            profit / revenue
            if revenue > 0
            else 0
        )

        results.append({

            "discount_band":
                label,

            "discount_midpoint":
                (lower + upper) / 2,

            "opportunities":
                opportunities,

            "won_deals":
                won_deals,

            "win_rate":
                win_rate,

            "revenue":
                revenue,

            "profit":
                profit,

            "profit_margin":
                profit_margin,

            "avg_list_price":
                avg_list_price,

            "avg_won_deal_size":
                avg_deal_size,
        })

    return pd.DataFrame(
        results
    )


# ==========================================
# PRODUCT-LEVEL PRICING DATA
# ==========================================

def build_product_analysis(
    df
):

    results = []

    for product in sorted(
        df["product"].dropna().unique()
    ):

        product_df = df[
            df["product"] == product
        ]

        if len(product_df) == 0:

            continue

        won_df = product_df[
            product_df["won"] == 1
        ]

        opportunities = len(
            product_df
        )

        won_deals = int(
            product_df["won"].sum()
        )

        win_rate = (
            won_deals
            /
            opportunities
        )

        avg_list_price = (
            product_df["list_price"].mean()
        )

        avg_discount = (
            product_df["discount_pct"].mean()
        )

        revenue = (
            product_df["revenue"].sum()
        )

        profit = (
            product_df["profit"].sum()
        )

        margin = (
            profit / revenue
            if revenue > 0
            else 0
        )

        if len(won_df) > 0:

            avg_won_deal = (
                won_df["revenue"].mean()
            )

        else:

            avg_won_deal = 0

        results.append({

            "product":
                product,

            "opportunities":
                opportunities,

            "won_deals":
                won_deals,

            "win_rate":
                win_rate,

            "avg_list_price":
                avg_list_price,

            "avg_discount":
                avg_discount,

            "avg_won_deal_size":
                avg_won_deal,

            "revenue":
                revenue,

            "profit":
                profit,

            "profit_margin":
                margin,
        })

    return pd.DataFrame(
        results
    )


# ==========================================
# INTERPOLATE WIN RATE
# ==========================================

def estimate_win_rate(
    discount,
    historical
):

    discount = float(
        discount
    )

    x = (
        historical[
            "discount_midpoint"
        ]
        .values
    )

    y = (
        historical[
            "win_rate"
        ]
        .values
    )

    if len(x) == 0:

        return 0

    estimated = np.interp(
        discount,
        x,
        y
    )

    return float(
        np.clip(
            estimated,
            0,
            1
        )
    )


# ==========================================
# ESTIMATE PROFIT MARGIN
# ==========================================

def estimate_profit_margin(
    discount,
    historical
):

    discount = float(
        discount
    )

    x = (
        historical[
            "discount_midpoint"
        ]
        .values
    )

    y = (
        historical[
            "profit_margin"
        ]
        .values
    )

    if len(x) == 0:

        return 0

    estimated = np.interp(
        discount,
        x,
        y
    )

    return float(
        np.clip(
            estimated,
            0,
            1
        )
    )


# ==========================================
# PRICING SCENARIO
# ==========================================

def simulate_pricing_scenario(
    discount,
    historical,
    product_data
):

    discount = float(
        discount
    )

    avg_list_price = float(
        product_data["avg_list_price"]
    )

    opportunities = int(
        product_data["opportunities"]
    )

    # --------------------------------------
    # CURRENT PRICING
    # --------------------------------------

    final_price = (
        avg_list_price
        *
        (1 - discount)
    )

    # --------------------------------------
    # ESTIMATED WIN RATE
    # --------------------------------------

    estimated_win_rate = (
        estimate_win_rate(
            discount,
            historical
        )
    )

    # --------------------------------------
    # EXPECTED WON DEALS
    # --------------------------------------

    expected_won_deals = (
        opportunities
        *
        estimated_win_rate
    )

    # --------------------------------------
    # EXPECTED REVENUE
    # --------------------------------------

    expected_revenue = (
        expected_won_deals
        *
        final_price
    )

    # --------------------------------------
    # PROFIT MARGIN
    # --------------------------------------

    estimated_margin = (
        estimate_profit_margin(
            discount,
            historical
        )
    )

    # --------------------------------------
    # EXPECTED PROFIT
    # --------------------------------------

    expected_profit = (
        expected_revenue
        *
        estimated_margin
    )

    return {

        "product":
            product_data["product"],

        "discount":
            discount,

        "discount_band":
            get_discount_band(
                discount
            ),

        "estimated_win_rate":
            estimated_win_rate,

        "expected_won_deals":
            expected_won_deals,

        "estimated_final_price":
            final_price,

        "estimated_revenue":
            expected_revenue,

        "estimated_profit_margin":
            estimated_margin,

        "estimated_profit":
            expected_profit,
    }


# ==========================================
# BUILD SCENARIO TABLE
# ==========================================

def build_pricing_scenarios(
    df
):

    historical = (
        build_discount_analysis(
            df
        )
    )

    product_analysis = (
        build_product_analysis(
            df
        )
    )

    scenarios = []

    discount_levels = [
        0.00,
        0.05,
        0.10,
        0.15,
        0.20,
        0.25,
        0.30,
    ]

    for _, product_row in (
        product_analysis.iterrows()
    ):

        for discount in (
            discount_levels
        ):

            result = (
                simulate_pricing_scenario(
                    discount,
                    historical,
                    product_row
                )
            )

            scenarios.append(
                result
            )

    return (
        pd.DataFrame(scenarios),
        historical,
        product_analysis
    )


# ==========================================
# FIND BEST PROFIT SCENARIO
# ==========================================

def find_best_profit_scenario(
    scenarios
):

    idx = (
        scenarios[
            "estimated_profit"
        ]
        .idxmax()
    )

    return scenarios.loc[
        idx
    ]


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    print(
        "\n========== PRICING SIMULATOR =========="
    )

    # --------------------------------------
    # LOAD
    # --------------------------------------

    sales = load_sales_data()

    sales = prepare_pricing_data(
        sales
    )

    print(
        f"Sales opportunities: "
        f"{len(sales):,}"
    )

    print(
        f"Products analyzed: "
        f"{sales['product'].nunique()}"
    )

    # --------------------------------------
    # HISTORICAL ANALYSIS
    # --------------------------------------

    historical = (
        build_discount_analysis(
            sales
        )
    )

    print(
        "\n========== HISTORICAL DISCOUNT ANALYSIS =========="
    )

    print(
        historical[
            [
                "discount_band",
                "opportunities",
                "won_deals",
                "win_rate",
                "profit_margin",
            ]
        ]
        .to_string(
            index=False
        )
    )

    # --------------------------------------
    # BUILD SCENARIOS
    # --------------------------------------

    (
        scenarios,
        historical,
        product_analysis
    ) = build_pricing_scenarios(
        sales
    )

    # --------------------------------------
    # SAVE
    # --------------------------------------

    os.makedirs(
        "data/processed",
        exist_ok=True
    )

    scenarios.to_csv(
        OUTPUT_PATH,
        index=False
    )

    # --------------------------------------
    # BEST SCENARIOS
    # --------------------------------------

    print(
        "\n========== BEST PROFIT SCENARIOS =========="
    )

    for product in sorted(
        scenarios["product"].unique()
    ):

        product_scenarios = scenarios[
            scenarios["product"]
            == product
        ]

        best = (
            find_best_profit_scenario(
                product_scenarios
            )
        )

        print(
            f"\nProduct: {product}"
        )

        print(
            f"Recommended discount: "
            f"{best['discount']:.0%}"
        )

        print(
            f"Estimated win rate: "
            f"{best['estimated_win_rate']:.2%}"
        )

        print(
            f"Estimated revenue: "
            f"${best['estimated_revenue']:,.2f}"
        )

        print(
            f"Estimated profit: "
            f"${best['estimated_profit']:,.2f}"
        )

        print(
            f"Estimated margin: "
            f"{best['estimated_profit_margin']:.2%}"
        )

    # --------------------------------------
    # SAMPLE SCENARIOS
    # --------------------------------------

    print(
        "\n========== SAMPLE SCENARIOS =========="
    )

    print(
        scenarios[
            [
                "product",
                "discount",
                "estimated_win_rate",
                "estimated_revenue",
                "estimated_profit",
                "estimated_profit_margin",
            ]
        ]
        .head(15)
        .to_string(
            index=False
        )
    )

    print(
        "\nPricing scenarios saved to:"
    )

    print(
        OUTPUT_PATH
    )