import os
import joblib
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "genny_dataset.csv")
MODEL_FOLDER = os.path.join(BASE_DIR, "models")

os.makedirs(MODEL_FOLDER, exist_ok=True)


df = pd.read_csv(DATASET_PATH)


df["training_text"] = (
    df["question"].fillna("")
    + " KEYWORDS: "
    + df["keywords"].fillna("")
)


X = df["training_text"]


def train_model(X, y, filename):

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(2, 5),
                min_df=1,
                max_features=10000
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=3000
            )
        )
    ])

    model.fit(X, y)

    path = os.path.join(
        MODEL_FOLDER,
        filename
    )

    joblib.dump(model, path)

    print("Saved:", path)

    return model


print("Training difficulty model...")

train_model(
    X,
    df["difficulty"],
    "difficulty_model.pkl"
)


print("Training question type model...")

train_model(
    X,
    df["type"],
    "type_model.pkl"
)


print("\nGENNY ML TRAINING FINISHED")