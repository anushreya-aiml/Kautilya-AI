from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC


# --------------------------------------------------
# 1. Load dataset
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents
DATA_PATH = BASE_DIR / "data" / "incidents.csv"

df = pd.read_csv(DATA_PATH)

print("Dataset loaded.")
print(f"Number of records: {len(df)}")

print("\nClass distribution:")
print(df["severity"].value_counts().sort_index())


# --------------------------------------------------
# 2. Separate input and target
# --------------------------------------------------

X = df["description"]
y = df["severity"]


# --------------------------------------------------
# 3. Train/test split
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y,
)


print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))


# --------------------------------------------------
# 4. Define baseline models
# --------------------------------------------------

models = {
    "Logistic Regression": Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
            ),
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
            ),
        ),
    ]),
    
    "Linear SVM": Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                lowercase=True,
                ngram_range=(1, 2),
            ),
        ),
        (
            "classifier",
            LinearSVC(),
        ),
    ]),
}


# --------------------------------------------------
# 5. Cross-validation
# --------------------------------------------------

print("\n==============================")
print("CROSS-VALIDATION")
print("==============================")

cv_results = {}

for name, model in models.items():
    scores = cross_val_score(
        model,
        X_train,
        y_train,
        cv=5,
        scoring="accuracy",
    )

    cv_results[name] = scores.mean()

    print(f"\n{name}")
    print("Fold scores:", scores)
    print(f"Mean accuracy: {scores.mean():.2%}")


# --------------------------------------------------
# 6. Select best baseline model
# --------------------------------------------------

best_model_name = max(
    cv_results,
    key=cv_results.get,
)

best_model = models[best_model_name]

print("\n==============================")
print("BEST BASELINE")
print("==============================")

print("Model:", best_model_name)
print(f"CV accuracy: {cv_results[best_model_name]:.2%}")


# --------------------------------------------------
# 7. Train best model on training data
# --------------------------------------------------

best_model.fit(X_train, y_train)


# --------------------------------------------------
# 8. Evaluate on unseen test data
# --------------------------------------------------

y_pred = best_model.predict(X_test)

test_accuracy = accuracy_score(y_test, y_pred)

print("\n==============================")
print("TEST RESULTS")
print("==============================")

print(f"Test accuracy: {test_accuracy:.2%}")

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0,
    )
)


# --------------------------------------------------
# 9. Save model
# --------------------------------------------------

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

MODEL_PATH = MODEL_DIR / "severity_baseline.joblib"

joblib.dump(best_model, MODEL_PATH)

print("\nModel saved to:")
print(MODEL_PATH)