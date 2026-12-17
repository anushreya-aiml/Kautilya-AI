
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


# 1. Define project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "ml" / "data" / "incidents.csv"
MODEL_DIR = BASE_DIR / "ml" / "models"
MODEL_PATH = MODEL_DIR / "severity_baseline.joblib"


def train_model():
    # 2. Load dataset
    print("Loading incident dataset...")

    df = pd.read_csv(DATA_PATH)

    # 3. Validate dataset
    required_columns = {"description", "severity"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Dataset must contain description and severity columns.")

    if df[list(required_columns)].isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    X = df["description"].astype(str)
    y = df["severity"].astype(int)

    print(f"Total records: {len(df)}")
    print("Severity distribution:")
    print(y.value_counts().sort_index())

    # 4. Split dataset into training and testing data
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y,
    )

    # 5. Create machine learning pipeline
    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=(1, 2),
            ),
        ),
        (
            "classifier",
            LogisticRegression(max_iter=1000),
        ),
    ])

    # 6. Train model
    print("\nTraining severity prediction model...")
    model.fit(X_train, y_train)

    # 7. Evaluate model
    predictions = model.predict(X_test)

    print("\nModel Evaluation")
    print("----------------")
    print("Accuracy:", accuracy_score(y_test, predictions))

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            labels=[1, 2, 3, 4, 5],
            zero_division=0,
        )
    )

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions, labels=[1, 2, 3, 4, 5]))

    # 8. Save trained model
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print(f"\nModel saved successfully at: {MODEL_PATH}")


if __name__ == "__main__":
    train_model()
