import os
import random
import pandas as pd


random.seed(42)


# ==========================================
# PAIN POINTS
# ==========================================

PAIN_POINTS = {
    "Analytics Suite": [
        "difficulty consolidating reporting across teams",
        "manual reporting takes too much time",
        "lack of visibility into business performance",
        "teams are relying heavily on spreadsheets",
    ],
    "Platform Pro": [
        "existing workflows are fragmented",
        "teams need a centralized platform",
        "current processes are inefficient",
        "multiple tools are difficult to manage",
    ],
    "Cloud Connect": [
        "data integration is difficult",
        "existing systems do not communicate well",
        "data pipelines require too much manual effort",
        "the team needs better system connectivity",
    ],
    "AI Assist": [
        "employees spend too much time on repetitive tasks",
        "the team wants to automate routine workflows",
        "manual knowledge work is slowing productivity",
        "the company wants to improve employee efficiency",
    ],
}


# ==========================================
# OBJECTIONS
# ==========================================

OBJECTIONS = {
    "price": [
        "the pricing is higher than expected",
        "the team is concerned about the overall cost",
        "the customer wants to understand the ROI before committing",
        "the proposed price is difficult to justify internally",
    ],
    "implementation": [
        "implementation time is a concern",
        "the customer is worried about deployment complexity",
        "the team is concerned about integration effort",
        "they want a clearer implementation timeline",
    ],
    "security": [
        "the security team needs more information",
        "the customer has concerns about data security",
        "the procurement team requires additional security documentation",
        "security approval is required before moving forward",
    ],
    "competition": [
        "the customer is also evaluating another vendor",
        "a competitor has offered a lower price",
        "the team is comparing the solution with another provider",
        "the customer wants to understand the differentiation from competitors",
    ],
}


# ==========================================
# BUYING SIGNALS
# ==========================================

BUYING_SIGNALS = [
    "the customer asked about implementation timelines",
    "the customer asked about the next steps",
    "the customer requested a proposal",
    "the customer wants to schedule a technical discussion",
    "the customer asked about contract terms",
    "the customer discussed potential rollout plans",
]


LOW_INTENT_SIGNALS = [
    "the customer is still evaluating options",
    "the customer wants to revisit the discussion next quarter",
    "the customer is not ready to make a decision",
    "the customer needs to discuss the proposal internally",
]


# ==========================================
# CREATE TRANSCRIPT
# ==========================================

def create_transcript(row):

    product = row["product"]
    segment = row["customer_segment"]

    competitor = row["competitor"]

    if pd.isna(competitor):
        competitor = "None"

    competitor = str(competitor)

    discount = float(row["discount_pct"])
    won = int(row["won"])

    # --------------------------------------
    # PAIN POINT
    # --------------------------------------

    pain_point = random.choice(
        PAIN_POINTS[product]
    )

    # --------------------------------------
    # OBJECTION
    # --------------------------------------

    if discount > 0.20:

        objection_type = "price"

    elif competitor != "None":

        objection_type = random.choice(
            ["competition", "price"]
        )

    else:

        objection_type = random.choice(
            ["implementation", "security", "price"]
        )

    objection = random.choice(
        OBJECTIONS[objection_type]
    )

    # --------------------------------------
    # COMPETITOR
    # --------------------------------------

    if competitor != "None":

        competitor_text = (
            f"The customer mentioned "
            f"{competitor} during the discussion."
        )

    else:

        competitor_text = (
            "The customer did not mention "
            "a direct competitor."
        )

    # --------------------------------------
    # BUYING INTENT
    # --------------------------------------

    if won == 1:

        buying_signal = random.choice(
            BUYING_SIGNALS
        )

        intent = "High"

    else:

        buying_signal = random.choice(
            LOW_INTENT_SIGNALS
        )

        intent = "Low"

    # --------------------------------------
    # TRANSCRIPT
    # --------------------------------------

    transcript = (
        f"Sales representative spoke with a "
        f"{segment} customer regarding "
        f"{product}. "

        f"The customer explained that "
        f"{pain_point}. "

        f"During the discussion, the customer "
        f"raised a concern that "
        f"{objection}. "

        f"{competitor_text} "

        f"The customer also said that "
        f"{buying_signal}. "

        f"The sales representative discussed "
        f"the expected business value and "
        f"potential implementation approach."
    )

    return transcript, intent


# ==========================================
# GENERATE TRANSCRIPTS
# ==========================================

def generate_transcripts(
    input_path="data/raw/sales_data.csv",
    output_path="data/raw/transcripts.csv"
):

    df = pd.read_csv(input_path)

    required_columns = [
        "customer_id",
        "product",
        "customer_segment",
        "competitor",
        "won",
        "discount_pct",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:

        raise ValueError(
            "Missing columns: "
            + ", ".join(missing_columns)
        )

    # --------------------------------------
    # CLEAN COMPETITOR
    # --------------------------------------

    df["competitor"] = (
        df["competitor"]
        .fillna("None")
        .replace(
            ["nan", "NaN", ""],
            "None"
        )
    )

    transcripts = []

    # --------------------------------------
    # CREATE ONE UNIQUE ID PER OPPORTUNITY
    # --------------------------------------

    for index, row in df.iterrows():

        opportunity_id = (
            f"OPP-{index + 1:05d}"
        )

        transcript, intent = (
            create_transcript(row)
        )

        transcripts.append({

            "opportunity_id":
                opportunity_id,

            "customer_id":
                row["customer_id"],

            "product":
                row["product"],

            "customer_segment":
                row["customer_segment"],

            "competitor":
                row["competitor"],

            "won":
                row["won"],

            "transcript":
                transcript,

            "buying_intent":
                intent,
        })

    transcript_df = pd.DataFrame(
        transcripts
    )

    # --------------------------------------
    # DATA QUALITY CHECK
    # --------------------------------------

    transcript_df["competitor"] = (
        transcript_df["competitor"]
        .fillna("None")
    )

    transcript_df["transcript"] = (
        transcript_df["transcript"]
        .fillna("")
    )

    # Check duplicate opportunity IDs

    duplicate_ids = (
        transcript_df["opportunity_id"]
        .duplicated()
        .sum()
    )

    # --------------------------------------
    # SAVE
    # --------------------------------------

    os.makedirs(
        "data/raw",
        exist_ok=True
    )

    transcript_df.to_csv(
        output_path,
        index=False
    )

    return transcript_df, duplicate_ids


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    df, duplicate_ids = (
        generate_transcripts()
    )

    print(
        "Sales transcripts generated successfully!"
    )

    print(
        f"Transcripts: {len(df):,}"
    )

    print(
        f"Unique Customers: "
        f"{df['customer_id'].nunique():,}"
    )

    print(
        f"Unique Opportunities: "
        f"{df['opportunity_id'].nunique():,}"
    )

    print(
        f"Duplicate Opportunity IDs: "
        f"{duplicate_ids}"
    )

    print(
        f"Competitor NaN values: "
        f"{df['competitor'].isna().sum()}"
    )

    print("\nPreview:")

    print(
        df[
            [
                "opportunity_id",
                "customer_id",
                "product",
                "competitor",
                "buying_intent",
            ]
        ]
        .head(5)
        .to_string(index=False)
    )