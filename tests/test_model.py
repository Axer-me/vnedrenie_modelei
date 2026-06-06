from pathlib import Path

import pytest

from src.credit_default.config import DATA_PATH, MODEL_V1_PATH
from src.credit_default.train import train_and_save


def test_dataset_exists():
    assert DATA_PATH.exists()


def test_train_and_save_models(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "src.credit_default.train.MODEL_V1_PATH",
        tmp_path / "model_v1.joblib",
    )
    monkeypatch.setattr(
        "src.credit_default.train.MODEL_V2_PATH",
        tmp_path / "model_v2.joblib",
    )
    monkeypatch.setattr(
        "src.credit_default.train.METADATA_PATH",
        tmp_path / "model_metadata.json",
    )

    metadata = train_and_save(DATA_PATH)
    assert "models" in metadata
    assert metadata["models"]["v1"]["metrics"]["f1"] > 0
    assert metadata["models"]["v2"]["metrics"]["f1"] > 0
    assert (tmp_path / "model_v1.joblib").exists()
    assert (tmp_path / "model_v2.joblib").exists()


@pytest.mark.skipif(not MODEL_V1_PATH.exists(), reason="Обученная модель не найдена")
def test_saved_model_exists():
    assert MODEL_V1_PATH.exists()
