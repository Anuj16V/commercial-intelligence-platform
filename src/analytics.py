import pandas as pd


def calculate_kpis(df):
    """
    Calculate high-level commercial KPIs.
    """

    total_opportunities = len(df)

    won_df = df[df["won"] == 1].copy()

    won_deals = len(won_df)

    # Pipeline value = potential value of all opportunities
    pipeline_value = df["list_price"].sum()

    # Realized revenue = revenue from won deals
    realized_revenue = won_df["revenue"].sum()

    # Profit generated from won deals
    total_profit = won_df["profit"].sum()

    # Overall profit margin
    profit_margin = (
        total_profit / realized_revenue
        if realized_revenue > 0
        else 0
    )

    # Percentage of opportunities converted into won deals
    win_rate = (
        won_deals / total_opportunities
        if total_opportunities > 0
        else 0
    )

    # Average revenue per WON deal
    avg_won_deal_size = (
        won_df["revenue"].mean()
        if won_deals > 0
        else 0
    )

    # Average discount across all opportunities
    avg_discount = df["discount_pct"].mean()

    # Average sales cycle for won deals
    avg_won_sales_cycle = (
        won_df["sales_cycle_days"].mean()
        if won_deals > 0
        else 0
    )

    # Average discount on won deals
    avg_won_discount = (
        won_df["discount_pct"].mean()
        if won_deals > 0
        else 0
    )

    return {
        "total_opportunities": total_opportunities,
        "won_deals": won_deals,
        "pipeline_value": pipeline_value,
        "realized_revenue": realized_revenue,
        "total_profit": total_profit,
        "profit_margin": profit_margin,
        "win_rate": win_rate,
        "avg_won_deal_size": avg_won_deal_size,
        "avg_discount": avg_discount,
        "avg_won_discount": avg_won_discount,
        "avg_won_sales_cycle": avg_won_sales_cycle,
    }


def segment_analysis(df):
    """
    Analyze commercial performance by customer segment.
    """

    result = (
        df.groupby("customer_segment")
        .agg(
            opportunities=("customer_id", "count"),
            won_deals=("won", "sum"),
            pipeline_value=("list_price", "sum"),
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            avg_discount=("discount_pct", "mean"),
            avg_sales_cycle=("sales_cycle_days", "mean"),
        )
        .reset_index()
    )

    result["win_rate"] = (
        result["won_deals"]
        / result["opportunities"]
    )

    result["profit_margin"] = (
        result["profit"]
        / result["revenue"]
    ).fillna(0)

    result["avg_won_deal_size"] = (
        result["revenue"]
        / result["won_deals"]
    ).fillna(0)

    return result.sort_values(
        "revenue",
        ascending=False
    )


def regional_analysis(df):
    """
    Analyze commercial performance by region.
    """

    result = (
        df.groupby("region")
        .agg(
            opportunities=("customer_id", "count"),
            won_deals=("won", "sum"),
            pipeline_value=("list_price", "sum"),
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            avg_discount=("discount_pct", "mean"),
        )
        .reset_index()
    )

    result["win_rate"] = (
        result["won_deals"]
        / result["opportunities"]
    )

    result["profit_margin"] = (
        result["profit"]
        / result["revenue"]
    ).fillna(0)

    result["avg_won_deal_size"] = (
        result["revenue"]
        / result["won_deals"]
    ).fillna(0)

    return result.sort_values(
        "revenue",
        ascending=False
    )


def product_analysis(df):
    """
    Analyze product-level commercial performance.
    """

    result = (
        df.groupby("product")
        .agg(
            opportunities=("customer_id", "count"),
            won_deals=("won", "sum"),
            pipeline_value=("list_price", "sum"),
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            avg_discount=("discount_pct", "mean"),
        )
        .reset_index()
    )

    result["win_rate"] = (
        result["won_deals"]
        / result["opportunities"]
    )

    result["profit_margin"] = (
        result["profit"]
        / result["revenue"]
    ).fillna(0)

    result["avg_won_deal_size"] = (
        result["revenue"]
        / result["won_deals"]
    ).fillna(0)

    return result.sort_values(
        "revenue",
        ascending=False
    )


def funnel_analysis(df):
    """
    Analyze the sales funnel.
    """

    funnel_order = [
        "Qualified",
        "Proposal",
        "Negotiation",
        "Closed Won",
        "Closed Lost",
    ]

    result = (
        df["deal_stage"]
        .value_counts()
        .reindex(funnel_order)
        .fillna(0)
        .reset_index()
    )

    result.columns = [
        "deal_stage",
        "deal_count"
    ]

    return result


def pricing_analysis(df):
    """
    Analyze pricing, discounting and profitability.
    """

    result = (
        df.groupby("product")
        .agg(
            avg_list_price=("list_price", "mean"),
            avg_final_price=("final_price", "mean"),
            avg_discount=("discount_pct", "mean"),
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            won_deals=("won", "sum"),
            opportunities=("customer_id", "count"),
        )
        .reset_index()
    )

    result["win_rate"] = (
        result["won_deals"]
        / result["opportunities"]
    )

    result["profit_margin"] = (
        result["profit"]
        / result["revenue"]
    ).fillna(0)

    return result.sort_values(
        "avg_discount",
        ascending=False
    )

def discount_analysis(df):
    """
    Analyze the relationship between discounting,
    win rate and profitability.
    """

    bins = [
        0,
        0.05,
        0.10,
        0.15,
        0.20,
        0.25,
        0.30
    ]

    labels = [
        "0-5%",
        "5-10%",
        "10-15%",
        "15-20%",
        "20-25%",
        "25-30%"
    ]

    analysis_df = df.copy()

    analysis_df["discount_band"] = pd.cut(
        analysis_df["discount_pct"],
        bins=bins,
        labels=labels,
        include_lowest=True
    )

    result = (
        analysis_df
        .groupby(
            "discount_band",
            observed=True
        )
        .agg(
            opportunities=("customer_id", "count"),
            won_deals=("won", "sum"),
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            avg_deal_size=("list_price", "mean")
        )
        .reset_index()
    )

    result["win_rate"] = (
        result["won_deals"]
        / result["opportunities"]
    )

    result["profit_margin"] = (
        result["profit"]
        / result["revenue"]
    ).fillna(0)

    return result