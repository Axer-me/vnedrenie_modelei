import os
from pathlib import Path

import pandas as pd
from flask import Blueprint, current_app, jsonify, request

from src.api.ab_router import select_model_version
from src.api.logging_config import log_event
from src.credit_default.config import FEATURE_COLUMNS, METADATA_PATH
from src.credit_default.features import validate_input_features
from src.credit_default.model_loader import load_metadata

api_bp = Blueprint("api", __name__)


def _predict_with_model(model, features: dict) -> tuple[int, float]:
    frame = pd.DataFrame([features])
    prediction = int(model.predict(frame)[0])
    probability = float(model.predict_proba(frame)[0][1])
    return prediction, probability


@api_bp.route("/health", methods=["GET"])
def health():
    models_loaded = current_app.config.get("MODELS_LOADED", False)
    status = "healthy" if models_loaded else "unhealthy"
    code = 200 if models_loaded else 503

    response = {
        "status": status,
        "models_loaded": models_loaded,
        "available_versions": ["v1", "v2"],
    }

    log_event(
        current_app.logger,
        "health_check",
        status=status,
        models_loaded=models_loaded,
    )
    return jsonify(response), code


@api_bp.route("/predict", methods=["POST"])
def predict():
    if not current_app.config.get("MODELS_LOADED", False):
        return jsonify({"error": "Models are not loaded"}), 503

    payload = request.get_json(silent=True)
    if payload is None:
        return jsonify({"error": "Запрос должен быть в формате JSON"}), 400

    try:
        features = validate_input_features(payload.get("features", payload))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    client_id = payload.get("client_id")
    force_version = payload.get("model_version")
    if force_version is not None and force_version not in ("v1", "v2"):
        return jsonify({"error": "Версия модели должна быть 'v1' или 'v2'"}), 400

    version = select_model_version(client_id=client_id, force_version=force_version)
    model = current_app.config["MODELS"][version]
    prediction, probability = _predict_with_model(model, features)

    response = {
        "prediction": prediction,
        "probability": round(probability, 4),
        "model_version": version,
        "default_label": "default" if prediction == 1 else "no_default",
    }

    log_event(
        current_app.logger,
        "prediction",
        client_id=client_id,
        model_version=version,
        prediction=prediction,
        probability=round(probability, 4),
    )
    return jsonify(response), 200


@api_bp.route("/models/info", methods=["GET"])
def models_info():
    metadata_path = Path(os.getenv("METADATA_PATH", str(METADATA_PATH)))
    if not metadata_path.exists():
        return jsonify({"error": "Метаданные модели не найдены"}), 404

    metadata = load_metadata(metadata_path)
    return jsonify(metadata), 200


@api_bp.route("/schema", methods=["GET"])
def schema():
    return jsonify({"required_features": FEATURE_COLUMNS}), 200
