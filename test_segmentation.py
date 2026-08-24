import pandas as pd

from src.segmentation import (
    prepare_customer_features,
    perform_customer_segmentation,
    summarize_clusters,
)


# Load data
df = pd.read_csv(
    "data/raw/sales_data.csv"
)


# Prepare customer-level features
customer_features = (
    prepare_customer_features(df)
)


print("\n========== CUSTOMER FEATURES ==========")

print(
    customer_features.head()
)


# Perform clustering
customer_features, model, scaler = (
    perform_customer_segmentation(
        customer_features,
        n_clusters=4
    )
)


print("\n========== CUSTOMER SEGMENTS ==========")

print(
    customer_features.head(20)
)


# Summarize clusters
summary = summarize_clusters(
    customer_features
)


print("\n========== CLUSTER SUMMARY ==========")

print(
    summary.to_string(index=False)
)