import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

from transcript_analyzer import analyze_transcripts


# ==========================================
# LOAD ORIGINAL TRANSCRIPTS
# ==========================================

original = pd.read_csv(
    "data/raw/transcripts.csv"
)


# ==========================================
# RUN NLP ANALYSIS
# ==========================================

predicted = analyze_transcripts(
    input_path="data/raw/transcripts.csv",
    output_path="data/processed/transcript_insights.csv",
)


# ==========================================
# COMPARE GROUND TRUTH VS PREDICTION
# ==========================================

y_true = original[
    "buying_intent"
]

y_pred = predicted[
    "buying_intent_predicted"
]


# ==========================================
# ACCURACY
# ==========================================

accuracy = accuracy_score(
    y_true,
    y_pred
)


print("\n========== NLP EVALUATION ==========")

print(
    f"Buying Intent Accuracy: "
    f"{accuracy:.2%}"
)


# ==========================================
# CLASSIFICATION REPORT
# ==========================================

print(
    "\n========== CLASSIFICATION REPORT =========="
)

print(
    classification_report(
        y_true,
        y_pred
    )
)


# ==========================================
# CONFUSION MATRIX
# ==========================================

print(
    "\n========== CONFUSION MATRIX =========="
)

cm = confusion_matrix(
    y_true,
    y_pred
)

print(cm)