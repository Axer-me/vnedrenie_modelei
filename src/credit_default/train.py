"""Обучение моделей v1 и v2."""

import json
from pathlib import Path

import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import (
    DATA_PATH,
    FEATURE_COLUMNS,
    METADATA_PATH,
    MODEL_V1_PATH,
    MODEL_V2_PATH,
    RANDOM_STATE,
    TEST_SIZE,
)
from .features import load_dataset, split_features_target
from .model_loader import save_metadata, save_model


def build_v1_pipeline() -> Pipeline:
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "model",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def build_v2_pipeline() -> Pipeline:
    return Pipeline(
        [
            (
                "model",
                GradientBoostingClassifier(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=3,
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def evaluate_model(model: Pipeline, X_test: pd.DataFrame, y_test: pd.Series) -> dict:
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    return {
        "f1": round(float(f1_score(y_test, y_pred)), 4),
        "precision": round(float(precision_score(y_test, y_pred)), 4),
        "recall": round(float(recall_score(y_test, y_pred)), 4),
        "roc_auc": round(float(roc_auc_score(y_test, y_proba)), 4),
    }


def train_and_save(data_path: Path = DATA_PATH) -> dict:
    df = load_dataset(data_path)
    X, y = split_features_target(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    model_v1 = build_v1_pipeline()
    model_v1.fit(X_train, y_train)
    metrics_v1 = evaluate_model(model_v1, X_test, y_test)
    save_model(model_v1, MODEL_V1_PATH)

    model_v2 = build_v2_pipeline()
    model_v2.fit(X_train, y_train)
    metrics_v2 = evaluate_model(model_v2, X_test, y_test)
    save_model(model_v2, MODEL_V2_PATH)

    metadata = {
        "feature_columns": FEATURE_COLUMNS,
        "models": {
            "v1": {
                "name": "LogisticRegression",
                "path": str(MODEL_V1_PATH.name),
                "metrics": metrics_v1,
            },
            "v2": {
                "name": "GradientBoostingClassifier",
                "path": str(MODEL_V2_PATH.name),
                "metrics": metrics_v2,
            },
        },
        "test_size": TEST_SIZE,
        "random_state": RANDOM_STATE,
    }
    save_metadata(metadata, METADATA_PATH)
    return metadata


if __name__ == "__main__":
    result = train_and_save()
    print(json.dumps(result, indent=2, ensure_ascii=False))
