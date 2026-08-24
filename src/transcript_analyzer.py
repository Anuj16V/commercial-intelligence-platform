import os
import re
import pandas as pd


# ==========================================
# PAIN POINT VOCABULARY
# ==========================================

PAIN_POINT_KEYWORDS = {
    "Reporting & Visibility": [
        "reporting",
        "visibility",
        "spreadsheets",
        "consolidating reporting",
    ],

    "Workflow Efficiency": [
        "inefficient",
        "fragmented",
        "manual",
        "repetitive",
        "productivity",
    ],

    "Data Integration": [
        "data integration",
        "data pipelines",
        "system connectivity",
        "systems do not communicate",
    ],

    "Automation": [
        "automate",
        "automation",
        "repetitive tasks",
        "employee efficiency",
    ],
}


# ==========================================
# OBJECTION PHRASES
# ==========================================

OBJECTION_KEYWORDS = {
    "Pricing": [
        "pricing is higher",
        "concerned about the overall cost",
        "difficult to justify internally",
        "lower price",
    ],

    "Implementation": [
        "implementation time is a concern",
        "worried about deployment complexity",
        "concerned about integration effort",
        "clearer implementation timeline",
    ],

    "Security": [
        "security team needs",
        "concerns about data security",
        "security documentation",
        "security approval",
    ],

    "Competition": [
        "evaluating another vendor",
        "competitor has offered",
        "comparing the solution",
        "differentiation from competitors",
    ],
}


# ==========================================
# BUYING SIGNALS
# ==========================================

BUYING_SIGNAL_KEYWORDS = [
    "asked about implementation timelines",
    "asked about the next steps",
    "requested a proposal",
    "schedule a technical discussion",
    "asked about contract terms",
    "discussed potential rollout plans",
]


LOW_INTENT_KEYWORDS = [
    "still evaluating options",
    "revisit the discussion next quarter",
    "not ready to make a decision",
    "discuss the proposal internally",
]


# ==========================================
# SENTIMENT
# ==========================================

NEGATIVE_KEYWORDS = [
    "concern",
    "worried",
    "difficult",
    "difficulty",
    "higher than expected",
    "not ready",
    "inefficient",
]


POSITIVE_KEYWORDS = [
    "business value",
    "rollout plans",
    "next steps",
    "requested a proposal",
    "contract terms",
    "implementation timelines",
]


# ==========================================
# TEXT CLEANING
# ==========================================

def clean_text(text):

    text = str(text)

    text = text.lower()

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==========================================
# PAIN POINT DETECTION
# ==========================================

def detect_pain_point(text):

    text = clean_text(text)

    detected = []

    for category, keywords in (
        PAIN_POINT_KEYWORDS.items()
    ):

        for keyword in keywords:

            if keyword in text:

                detected.append(
                    category
                )

                break

    if not detected:

        return "Not Identified"

    return ", ".join(
        sorted(set(detected))
    )


# ==========================================
# OBJECTION DETECTION
# ==========================================

def detect_objections(text):

    text = clean_text(text)

    detected = []

    for category, keywords in (
        OBJECTION_KEYWORDS.items()
    ):

        for keyword in keywords:

            if keyword in text:

                detected.append(
                    category
                )

                break

    if not detected:

        return "Not Identified"

    return ", ".join(
        sorted(set(detected))
    )


# ==========================================
# COMPETITOR EXTRACTION
# ==========================================

def extract_competitor(text):

    text = str(text)

    competitors = [
        "Competitor A",
        "Competitor B",
        "Competitor C",
    ]

    detected = []

    for competitor in competitors:

        if competitor.lower() in text.lower():

            detected.append(
                competitor
            )

    if not detected:

        return "None"

    return ", ".join(
        detected
    )


# ==========================================
# BUYING INTENT
# ==========================================

def detect_buying_intent(text):

    text = clean_text(text)

    high_score = 0
    low_score = 0

    for keyword in BUYING_SIGNAL_KEYWORDS:

        if keyword in text:

            high_score += 1

    for keyword in LOW_INTENT_KEYWORDS:

        if keyword in text:

            low_score += 1

    if high_score > low_score:

        return "High"

    if low_score > high_score:

        return "Low"

    return "Moderate"


# ==========================================
# SENTIMENT
# ==========================================

def detect_sentiment(text):

    text = clean_text(text)

    positive_score = 0
    negative_score = 0

    for keyword in POSITIVE_KEYWORDS:

        if keyword in text:

            positive_score += 1

    for keyword in NEGATIVE_KEYWORDS:

        if keyword in text:

            negative_score += 1

    if positive_score > negative_score:

        return "Positive"

    if negative_score > positive_score:

        return "Negative"

    return "Neutral"


# ==========================================
# RECOMMENDATION
# ==========================================

def generate_recommendation(
    objection,
    buying_intent,
    competitor
):

    objection = str(objection)
    competitor = str(competitor)

    if "Pricing" in objection:

        return (
            "Demonstrate ROI and evaluate "
            "pricing flexibility."
        )

    if "Implementation" in objection:

        return (
            "Provide a clear implementation "
            "timeline and deployment plan."
        )

    if "Security" in objection:

        return (
            "Provide security documentation "
            "and address compliance concerns."
        )

    if "Competition" in objection:

        if (
            competitor != "None"
            and competitor != "nan"
        ):

            return (
                f"Differentiate against "
                f"{competitor} using value, "
                f"capabilities and ROI."
            )

        return (
            "Strengthen competitive positioning."
        )

    if buying_intent == "High":

        return (
            "Prioritize follow-up and move "
            "the opportunity toward closure."
        )

    if buying_intent == "Low":

        return (
            "Nurture the opportunity and "
            "re-engage when purchase intent increases."
        )

    return (
        "Continue qualification and identify "
        "the primary decision driver."
    )


# ==========================================
# ANALYZE ONE TRANSCRIPT
# ==========================================

def analyze_transcript(row):

    text = row["transcript"]

    pain_point = detect_pain_point(
        text
    )

    objection = detect_objections(
        text
    )

    competitor = extract_competitor(
        text
    )

    buying_intent = detect_buying_intent(
        text
    )

    sentiment = detect_sentiment(
        text
    )

    recommendation = generate_recommendation(
        objection,
        buying_intent,
        competitor
    )

    return {

        "opportunity_id":
            row["opportunity_id"],

        "customer_id":
            row["customer_id"],

        "product":
            row["product"],

        "pain_point":
            pain_point,

        "objection":
            objection,

        "competitor_detected":
            competitor,

        "buying_intent_predicted":
            buying_intent,

        "sentiment":
            sentiment,

        "recommendation":
            recommendation,
    }


# ==========================================
# ANALYZE COMPLETE DATASET
# ==========================================

def analyze_transcripts(
    input_path="data/raw/transcripts.csv",
    output_path=(
        "data/processed/"
        "transcript_insights.csv"
    )
):

    df = pd.read_csv(
        input_path
    )

    required_columns = [
        "opportunity_id",
        "customer_id",
        "product",
        "transcript",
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

    results = []

    for _, row in df.iterrows():

        results.append(
            analyze_transcript(row)
        )

    result_df = pd.DataFrame(
        results
    )

    os.makedirs(
        "data/processed",
        exist_ok=True
    )

    result_df.to_csv(
        output_path,
        index=False
    )

    return result_df


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    results = analyze_transcripts()

    print(
        "Transcript analysis completed!"
    )

    print(
        f"Analyzed transcripts: "
        f"{len(results):,}"
    )

    print(
        f"Unique opportunities: "
        f"{results['opportunity_id'].nunique():,}"
    )

    print(
        f"Duplicate opportunities: "
        f"{results['opportunity_id'].duplicated().sum()}"
    )

    print(
        "\n========== SAMPLE INSIGHTS =========="
    )

    print(
        results[
            [
                "opportunity_id",
                "customer_id",
                "product",
                "pain_point",
                "objection",
                "competitor_detected",
                "buying_intent_predicted",
                "sentiment",
            ]
        ]
        .head(5)
        .to_string(index=False)
    )

    print(
        "\n========== BUYING INTENT =========="
    )

    print(
        results[
            "buying_intent_predicted"
        ]
        .value_counts()
        .to_string()
    )

    print(
        "\n========== SENTIMENT =========="
    )

    print(
        results[
            "sentiment"
        ]
        .value_counts()
        .to_string()
    )

    print(
        "\n========== OBJECTIONS =========="
    )

    print(
        results[
            "objection"
        ]
        .value_counts()
        .to_string()
    )