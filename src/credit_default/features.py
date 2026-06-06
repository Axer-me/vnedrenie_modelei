import pandas as pd

from .config import FEATURE_COLUMNS, ID_COLUMN, TARGET_COLUMN


def load_dataset(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    return df[FEATURE_COLUMNS].copy()


def prepare_target(df: pd.DataFrame) -> pd.Series:
    return df[TARGET_COLUMN]


def split_features_target(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    features = prepare_features(df)
    target = prepare_target(df)
    return features, target


def validate_input_features(data: dict) -> dict:
    missing = [col for col in FEATURE_COLUMNS if col not in data]
    if missing:
        raise ValueError(f"Нехватает обязательных признаков: {missing}")

    extra = [col for col in data if col not in FEATURE_COLUMNS]
    if extra:
        raise ValueError(f"Неожиданные признаки: {extra}")

    return {col: data[col] for col in FEATURE_COLUMNS}
