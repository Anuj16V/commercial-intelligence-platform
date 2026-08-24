import pandas as pd

from src.analytics import (
    calculate_kpis,
    segment_analysis,
    regional_analysis,
    product_analysis,
    funnel_analysis,
    pricing_analysis,
    discount_analysis,
)

# Load dataset
df = pd.read_csv(
    "data/raw/sales_data.csv"
)


# =========================
# KPI ANALYSIS
# =========================

print("\n========== KPI ANALYSIS ==========")

kpis = calculate_kpis(df)

for key, value in kpis.items():

    if "margin" in key or "rate" in key or "discount" in key:

        print(
            f"{key}: {value:.2%}"
        )

    elif "value" in key or "revenue" in key or "profit" in key or "deal_size" in key:

        print(
            f"{key}: ${value:,.2f}"
        )

    elif "cycle" in key:

        print(
            f"{key}: {value:.1f} days"
        )

    else:

        print(
            f"{key}: {value:,.0f}"
        )


# =========================
# CUSTOMER SEGMENTS
# =========================

print("\n========== CUSTOMER SEGMENTS ==========")

print(
    segment_analysis(df)
    .to_string(index=False)
)


# =========================
# REGIONS
# =========================

print("\n========== REGIONAL ANALYSIS ==========")

print(
    regional_analysis(df)
    .to_string(index=False)
)


# =========================
# PRODUCTS
# =========================

print("\n========== PRODUCT ANALYSIS ==========")

print(
    product_analysis(df)
    .to_string(index=False)
)


# =========================
# SALES FUNNEL
# =========================

print("\n========== SALES FUNNEL ==========")

print(
    funnel_analysis(df)
    .to_string(index=False)
)


# =========================
# PRICING
# =========================

print("\n========== PRICING ANALYSIS ==========")

print(
    pricing_analysis(df)
    .to_string(index=False)
)

# =========================
# DISCOUNT ANALYSIS
# =========================

print("\n========== DISCOUNT ANALYSIS ==========")

print(
    discount_analysis(df)
    .to_string(index=False)
)