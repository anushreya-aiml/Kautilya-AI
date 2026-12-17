
from pathlib import Path

import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    make_scorer,
)
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_PATH = BASE_DIR / "ml" / "data" / "incidents.csv"


def build_models():
    return {
        "Logistic Regression": Pipeline([
            ("tfidf", TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
            )),
            ("classifier", LogisticRegression(max_iter=1000)),
        ]),
        "Linear SVM": Pipeline([
            ("tfidf", TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
            )),
            ("classifier", LinearSVC()),
        ]),
    }


def evaluate_models():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    required_columns = {"description", "severity"}
    if not required_columns.issubset(df.columns):
        raise ValueError("Dataset must contain description and severity.")

    if df[list(required_columns)].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    X = df["description"].astype(str).str.strip()
    y = pd.to_numeric(df["severity"], errors="raise").astype(int)

    if X.eq("").any():
        raise ValueError("Dataset contains blank descriptions.")

    if not y.isin([1, 2, 3, 4, 5]).all():
        raise ValueError("Severity must be between 1 and 5.")

    if y.value_counts().min() < 5:
        raise ValueError("Each class needs at least 5 records for 5-fold CV.")

    scoring = {
        "accuracy": make_scorer(accuracy_score),
        "macro_f1": make_scorer(
            f1_score, average="macro", zero_division=0
        ),
        "weighted_f1": make_scorer(
            f1_score, average="weighted", zero_division=0
        ),
        "mae": make_scorer(mean_absolute_error, greater_is_better=False),
    }

    cv = StratifiedKFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    print("KAUTILYA AI - MODEL COMPARISON")
    print("=" * 45)
    print(f"Dataset records: {len(df)}")
    print("\nRunning 5-fold stratified cross-validation...")

    results = []

    for name, model in build_models().items():
        scores = cross_validate(
            model,
            X,
            y,
            cv=cv,
            scoring=scoring,
            error_score="raise",
        )

        result = {
            "model": name,
            "accuracy": scores["test_accuracy"].mean(),
            "macro_f1": scores["test_macro_f1"].mean(),
            "weighted_f1": scores["test_weighted_f1"].mean(),
            "mae": -scores["test_mae"].mean(),
        }
        results.append(result)

        print(f"\n{name}")
        for metric, value in result.items():
            if metric != "model":
                print(f"{metric}: {value:.4f}")

    print("\nComparison summary")
    print("-" * 45)
    print(pd.DataFrame(results).to_string(index=False))

    print("\nEvaluation completed.")
    print("Note: Results are preliminary because the dataset is small and synthetic.")


if __name__ == "__main__":
    evaluate_models()
