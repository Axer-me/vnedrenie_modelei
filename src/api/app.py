import os
from pathlib import Path

from flask import Flask

from src.api.logging_config import setup_logging
from src.api.routes import api_bp
from src.credit_default.config import METADATA_PATH, MODEL_V1_PATH, MODEL_V2_PATH
from src.credit_default.model_loader import load_model


def create_app() -> Flask:
    app = Flask(__name__)
    app.logger = setup_logging()

    models_dir = Path(os.getenv("MODELS_DIR", str(MODEL_V1_PATH.parent)))
    model_v1_path = Path(os.getenv("MODEL_V1_PATH", str(models_dir / "model_v1.joblib")))
    model_v2_path = Path(os.getenv("MODEL_V2_PATH", str(models_dir / "model_v2.joblib")))

    try:
        models = {
            "v1": load_model(model_v1_path),
            "v2": load_model(model_v2_path),
        }
        app.config["MODELS"] = models
        app.config["MODELS_LOADED"] = True
        app.logger.info("Models v1 and v2 loaded successfully")
    except FileNotFoundError as exc:
        app.config["MODELS"] = {}
        app.config["MODELS_LOADED"] = False
        app.logger.error(f"Failed to load models: {exc}")

    app.config["METADATA_PATH"] = os.getenv("METADATA_PATH", str(METADATA_PATH))
    app.register_blueprint(api_bp)
    return app


app = create_app()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
