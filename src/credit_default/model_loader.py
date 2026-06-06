import json
from pathlib import Path

import joblib
from sklearn.base import BaseEstimator


def save_model(model: BaseEstimator, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)


def load_model(path: Path) -> BaseEstimator:
    if not path.exists():
        raise FileNotFoundError(f"Файл с моделью не найден: {path}")
    return joblib.load(path)


def save_metadata(metadata: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(metadata, file, indent=2, ensure_ascii=False)


def load_metadata(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Файл с метаданными не найден: {path}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)
