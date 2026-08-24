import os
import pandas as pd


# ==========================================
# CUSTOMER SEGMENT LABEL
# ==========================================

def assign_segment_label(row):

    if (
        row["avg_revenue"] >= 150000
        and row["avg_win_rate"] >= 0.55
    ):
        return "Strategic High-Value"

    if (
        row["avg_win_rate"] >= 0.65
        and row["avg_usage"] >= 550
    ):
        return "High-Conversion Growth"

    if (
        row["avg_deal_size"] >= 60000
        and row["avg_win_rate"] < 0.40
    ):
        return "High-Value Opportunity"

    return "Low-Conversion / Nurture"


# ==========================================
# CLUSTER PROFILES
# ==========================================

def build_cluster_profiles(customer_features):

    profiles = (
        customer_features
        .groupby("cluster")
        .agg(
            customers=("customer_id", "count"),

            avg_revenue=("revenue", "mean"),

            avg_deal_size=("deal_size", "mean"),

            avg_usage=("monthly_usage", "mean"),

            avg_support_tickets=(
                "support_tickets",
                "mean"
            ),

            avg_discount=(
                "discount_pct",
                "mean"
            ),

            avg_sales_cycle=(
                "sales_cycle_days",
                "mean"
            ),

            avg_win_rate=(
                "win_rate",
                "mean"
            ),
        )
        .reset_index()
    )

    profiles["segment_label"] = (
        profiles.apply(
            assign_segment_label,
            axis=1
        )
    )

    return profiles


# ==========================================
# RECOMMENDATION LOGIC
# ==========================================

def generate_recommendation(row):

    recommendations = []

    intent = str(
        row["buying_intent_predicted"]
    )

    objection = str(
        row["objection"]
    )

    competitor = str(
        row["competitor_detected"]
    )

    revenue = float(
        row["revenue"]
    )

    win_rate = float(
        row["win_rate"]
    )

    discount = float(
        row["discount_pct"]
    )

    profit_margin = float(
        row["profit_margin"]
    )

    # --------------------------------------
    # BUYING INTENT
    # --------------------------------------

    if intent == "High":

        recommendations.append(
            "Prioritize follow-up"
        )

    elif intent == "Low":

        recommendations.append(
            "Use nurture strategy"
        )

    # --------------------------------------
    # PRICING
    # --------------------------------------

    if "Pricing" in objection:

        if discount >= 0.20:

            recommendations.append(
                "Avoid additional blanket discounting"
            )

        else:

            recommendations.append(
                "Use ROI-based pricing discussion"
            )

    # --------------------------------------
    # IMPLEMENTATION
    # --------------------------------------

    if "Implementation" in objection:

        recommendations.append(
            "Provide implementation timeline"
        )

    # --------------------------------------
    # SECURITY
    # --------------------------------------

    if "Security" in objection:

        recommendations.append(
            "Provide security documentation"
        )

    # --------------------------------------
    # COMPETITION
    # --------------------------------------

    if "Competition" in objection:

        if (
            competitor != "None"
            and competitor != ""
            and competitor != "nan"
        ):

            recommendations.append(
                f"Strengthen differentiation "
                f"against {competitor}"
            )

        else:

            recommendations.append(
                "Strengthen competitive positioning"
            )

    # --------------------------------------
    # HIGH-VALUE OPPORTUNITY
    # --------------------------------------

    if revenue >= 50000:

        recommendations.append(
            "Assign senior sales attention"
        )

    # --------------------------------------
    # LOW WIN RATE
    # --------------------------------------

    if win_rate < 0.35:

        recommendations.append(
            "Review qualification before "
            "additional sales effort"
        )

    # --------------------------------------
    # HIGH DISCOUNT
    # --------------------------------------

    if discount >= 0.20:

        recommendations.append(
            "Monitor margin impact"
        )

    # --------------------------------------
    # LOW MARGIN
    # --------------------------------------

    if profit_margin < 0.35:

        recommendations.append(
            "Protect deal economics"
        )

    # --------------------------------------
    # REMOVE DUPLICATES
    # --------------------------------------

    recommendations = list(
        dict.fromkeys(
            recommendations
        )
    )

    if not recommendations:

        recommendations.append(
            "Continue standard sales follow-up"
        )

    return " | ".join(
        recommendations
    )


# ==========================================
# BUILD OPPORTUNITY RECOMMENDATIONS
# ==========================================

def build_opportunity_recommendations(
    sales_path="data/raw/sales_data.csv",

    transcript_path=(
        "data/processed/"
        "transcript_insights.csv"
    ),

    output_path=(
        "data/processed/"
        "commercial_recommendations.csv"
    )
):

    # ======================================
    # LOAD SALES DATA
    # ======================================

    sales = pd.read_csv(
        sales_path
    )

    # ======================================
    # CREATE UNIQUE OPPORTUNITY ID
    # ======================================

    sales["opportunity_id"] = [
        f"OPP-{i + 1:05d}"
        for i in range(len(sales))
    ]

    # ======================================
    # LOAD TRANSCRIPT INSIGHTS
    # ======================================

    transcripts = pd.read_csv(
        transcript_path
    )

    # ======================================
    # CLEAN TRANSCRIPT VALUES
    # ======================================

    text_columns = [
        "pain_point",
        "objection",
        "competitor_detected",
        "buying_intent_predicted",
        "sentiment",
    ]

    for column in text_columns:

        if column in transcripts.columns:

            transcripts[column] = (
                transcripts[column]
                .fillna("None")
                .astype(str)
            )

    # --------------------------------------
    # NORMALIZE COMPETITOR VALUES
    # --------------------------------------

    transcripts[
        "competitor_detected"
    ] = (
        transcripts[
            "competitor_detected"
        ]
        .replace(
            [
                "nan",
                "NaN",
                "None",
                "",
                "none"
            ],
            "None"
        )
        .fillna("None")
    )

    # ======================================
    # CHECK TRANSCRIPT UNIQUENESS
    # ======================================

    duplicate_transcripts = (
        transcripts[
            "opportunity_id"
        ]
        .duplicated()
        .sum()
    )

    if duplicate_transcripts > 0:

        raise ValueError(
            "Duplicate opportunity IDs found "
            "in transcript insights: "
            f"{duplicate_transcripts}"
        )

    # ======================================
    # CUSTOMER WIN RATE
    # ======================================

    customer_stats = (
        sales
        .groupby("customer_id")
        .agg(
            customer_revenue=(
                "revenue",
                "sum"
            ),

            customer_profit=(
                "profit",
                "sum"
            ),

            customer_opportunities=(
                "customer_id",
                "count"
            ),

            customer_wins=(
                "won",
                "sum"
            ),
        )
        .reset_index()
    )

    customer_stats[
        "customer_win_rate"
    ] = (
        customer_stats[
            "customer_wins"
        ]
        /
        customer_stats[
            "customer_opportunities"
        ]
    )

    # ======================================
    # MERGE USING UNIQUE OPPORTUNITY ID
    # ======================================

    merged = sales.merge(
        transcripts[
            [
                "opportunity_id",
                "pain_point",
                "objection",
                "competitor_detected",
                "buying_intent_predicted",
                "sentiment",
            ]
        ],

        on="opportunity_id",

        how="left",

        validate="one_to_one",
    )

    # ======================================
    # MERGE CUSTOMER STATISTICS
    # ======================================

    merged = merged.merge(
        customer_stats[
            [
                "customer_id",
                "customer_win_rate",
            ]
        ],

        on="customer_id",

        how="left",

        validate="many_to_one",
    )

    # ======================================
    # FINAL CLEANING
    # ======================================

    merged[
        "competitor_detected"
    ] = (
        merged[
            "competitor_detected"
        ]
        .fillna("None")
        .replace(
            [
                "nan",
                "NaN",
                "",
            ],
            "None"
        )
    )

    merged[
        "objection"
    ] = (
        merged[
            "objection"
        ]
        .fillna("Not Identified")
    )

    merged[
        "pain_point"
    ] = (
        merged[
            "pain_point"
        ]
        .fillna("Not Identified")
    )

    merged[
        "buying_intent_predicted"
    ] = (
        merged[
            "buying_intent_predicted"
        ]
        .fillna("Unknown")
    )

    merged[
        "sentiment"
    ] = (
        merged[
            "sentiment"
        ]
        .fillna("Neutral")
    )

    # ======================================
    # WIN RATE
    # ======================================

    merged["win_rate"] = (
        merged["customer_win_rate"]
    )

    # ======================================
    # GENERATE RECOMMENDATIONS
    # ======================================

    merged[
        "recommendation"
    ] = merged.apply(
        generate_recommendation,
        axis=1
    )

    # ======================================
    # FINAL OUTPUT
    # ======================================

    output_columns = [

        "opportunity_id",

        "customer_id",

        "customer_segment",

        "product",

        "region",

        "revenue",

        "profit",

        "profit_margin",

        "discount_pct",

        "win_rate",

        "pain_point",

        "objection",

        "competitor_detected",

        "buying_intent_predicted",

        "sentiment",

        "recommendation",
    ]

    output = merged[
        output_columns
    ].copy()

    # ======================================
    # DATA QUALITY CHECKS
    # ======================================

    duplicate_output = (
        output[
            "opportunity_id"
        ]
        .duplicated()
        .sum()
    )

    if duplicate_output > 0:

        raise ValueError(
            "Duplicate opportunities found "
            "in final output: "
            f"{duplicate_output}"
        )

    # ======================================
    # SAVE
    # ======================================

    os.makedirs(
        "data/processed",
        exist_ok=True
    )

    output.to_csv(
        output_path,
        index=False
    )

    return output


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    recommendations = (
        build_opportunity_recommendations()
    )

    print(
        "Commercial recommendation engine "
        "completed successfully!"
    )

    print(
        f"Opportunities analyzed: "
        f"{len(recommendations):,}"
    )

    print(
        f"Unique opportunities: "
        f"{recommendations['opportunity_id'].nunique():,}"
    )

    print(
        f"Duplicate opportunities: "
        f"{recommendations['opportunity_id'].duplicated().sum()}"
    )

    print(
        f"Missing competitors: "
        f"{recommendations['competitor_detected'].isna().sum()}"
    )

    print(
        "\n========== SAMPLE RECOMMENDATIONS =========="
    )

    print(
        recommendations[
            [
                "opportunity_id",
                "customer_id",
                "product",
                "revenue",
                "profit_margin",
                "objection",
                "buying_intent_predicted",
                "competitor_detected",
                "recommendation",
            ]
        ]
        .head(10)
        .to_string(index=False)
    )