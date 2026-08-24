import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans


def prepare_customer_features(df):
    """
    Prepare customer-level features for clustering.
    """

    customer_features = (
        df.groupby("customer_id")
        .agg(
            revenue=("revenue", "sum"),
            deal_size=("deal_size", "mean"),
            monthly_usage=("monthly_usage", "mean"),
            support_tickets=("support_tickets", "mean"),
            discount_pct=("discount_pct", "mean"),
            sales_cycle_days=("sales_cycle_days", "mean"),
            won_deals=("won", "sum"),
            opportunities=("customer_id", "count"),
        )
        .reset_index()
    )

    customer_features["win_rate"] = (
        customer_features["won_deals"]
        / customer_features["opportunities"]
    )

    return customer_features


def perform_customer_segmentation(
    customer_features,
    n_clusters=4,
    random_state=42
):
    """
    Perform K-Means customer segmentation.
    """

    features = [
        "revenue",
        "deal_size",
        "monthly_usage",
        "support_tickets",
        "discount_pct",
        "sales_cycle_days",
        "win_rate",
    ]

    X = customer_features[features].copy()

    # Standardize features
    scaler = StandardScaler()

    X_scaled = scaler.fit_transform(X)

    # K-Means clustering
    model = KMeans(
        n_clusters=n_clusters,
        random_state=random_state,
        n_init=10
    )

    customer_features["cluster"] = model.fit_predict(
        X_scaled
    )

    return customer_features, model, scaler


def summarize_clusters(customer_features):
    """
    Create a business summary of each cluster.
    """

    summary = (
        customer_features
        .groupby("cluster")
        .agg(
            customers=("customer_id", "count"),
            avg_revenue=("revenue", "mean"),
            avg_deal_size=("deal_size", "mean"),
            avg_usage=("monthly_usage", "mean"),
            avg_support_tickets=("support_tickets", "mean"),
            avg_discount=("discount_pct", "mean"),
            avg_sales_cycle=("sales_cycle_days", "mean"),
            avg_win_rate=("win_rate", "mean"),
        )
        .reset_index()
    )

    return summary