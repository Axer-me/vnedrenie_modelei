import json

import pytest

from src.api.ab_router import select_model_version
from src.credit_default.features import validate_input_features


SAMPLE_FEATURES = {
    "LIMIT_BAL": 20000,
    "SEX": 2,
    "EDUCATION": 2,
    "MARRIAGE": 1,
    "AGE": 24,
    "PAY_0": 2,
    "PAY_2": 2,
    "PAY_3": -1,
    "PAY_4": -1,
    "PAY_5": -2,
    "PAY_6": -2,
    "BILL_AMT1": 3913,
    "BILL_AMT2": 3102,
    "BILL_AMT3": 689,
    "BILL_AMT4": 0,
    "BILL_AMT5": 0,
    "BILL_AMT6": 0,
    "PAY_AMT1": 0,
    "PAY_AMT2": 689,
    "PAY_AMT3": 0,
    "PAY_AMT4": 0,
    "PAY_AMT5": 0,
    "PAY_AMT6": 0,
}


def test_validate_input_features_success():
    result = validate_input_features(SAMPLE_FEATURES)
    assert result == SAMPLE_FEATURES


def test_validate_input_features_missing():
    payload = SAMPLE_FEATURES.copy()
    del payload["AGE"]
    with pytest.raises(ValueError, match="Необходимые признаки отсутствуют"):
        validate_input_features(payload)


def test_ab_router_force_version():
    assert select_model_version(force_version="v1") == "v1"
    assert select_model_version(force_version="v2") == "v2"


def test_ab_router_deterministic_by_client_id():
    version_a = select_model_version(client_id="client-123")
    version_b = select_model_version(client_id="client-123")
    assert version_a == version_b


@pytest.fixture()
def client():
    from src.api.app import create_app

    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code in (200, 503)
    payload = response.get_json()
    assert "status" in payload
    assert "models_loaded" in payload


def test_schema_endpoint(client):
    response = client.get("/schema")
    assert response.status_code == 200
    payload = response.get_json()
    assert "required_features" in payload
    assert len(payload["required_features"]) == 23


def test_predict_endpoint(client):
    response = client.post(
        "/predict",
        data=json.dumps({"features": SAMPLE_FEATURES, "model_version": "v1"}),
        content_type="application/json",
    )

    if response.status_code == 503:
        pytest.skip("Модели не обучены")

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["prediction"] in (0, 1)
    assert 0 <= payload["probability"] <= 1
    assert payload["model_version"] == "v1"
