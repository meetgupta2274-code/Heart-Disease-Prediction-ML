"""Flask application for Heart Disease Prediction.

Routes:
  GET  /           - Renders the prediction form.
  POST /predict    - Validates inputs, runs model, redirects to /result.
  GET  /result     - Renders the prediction result page.
  POST /api/predict - JSON API; returns {"prediction": int, "label": str}.
  404 / 500        - Custom error pages.

Run with:
  python flask_app/app.py
from the project root directory.
"""

import json
import os
import pickle
import logging
from datetime import datetime, timezone

import numpy as np
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify,
)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Model loading
# ---------------------------------------------------------------------------
def _load_model(app: Flask) -> None:
    """Load the pickled model and attach it to app.config."""
    # Resolve path from the project root (two levels up from flask_app/).
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    model_path = os.path.join(project_root, "models", "heart_model.pkl")

    if not os.path.exists(model_path):
        logger.error("Model file not found at: %s", model_path)
        raise FileNotFoundError(f"Model not found: {model_path}")

    with open(model_path, "rb") as f:
        app.config["MODEL"] = pickle.load(f)

    logger.info("Model loaded from: %s", model_path)


# ---------------------------------------------------------------------------
# Input validation
# ---------------------------------------------------------------------------

# Expected fields with (min, max, cast_fn, is_float)
FIELD_SPECS = {
    "age":      (1,   120, int,   False),
    "sex":      (0,   1,   int,   False),
    "cp":       (0,   3,   int,   False),
    "trestbps": (50,  250, int,   False),
    "chol":     (100, 600, int,   False),
    "fbs":      (0,   1,   int,   False),
    "restecg":  (0,   2,   int,   False),
    "thalach":  (60,  220, int,   False),
    "exang":    (0,   1,   int,   False),
    "oldpeak":  (0.0, 10.0, float, True),
    "slope":    (0,   2,   int,   False),
    "ca":       (0,   3,   int,   False),
    "thal":     (1,   3,   int,   False),
}

FIELD_LABELS = {
    "age":      "Age",
    "sex":      "Sex",
    "cp":       "Chest Pain Type",
    "trestbps": "Resting Blood Pressure",
    "chol":     "Cholesterol",
    "fbs":      "Fasting Blood Sugar",
    "restecg":  "Rest ECG",
    "thalach":  "Max Heart Rate",
    "exang":    "Exercise Induced Angina",
    "oldpeak":  "ST Depression",
    "slope":    "Slope",
    "ca":       "Major Vessels",
    "thal":     "Thal",
}

# Ordered list mirrors the model's training feature order.
FEATURE_ORDER = [
    "age", "sex", "cp", "trestbps", "chol", "fbs",
    "restecg", "thalach", "exang", "oldpeak",
    "slope", "ca", "thal",
]


def _parse_and_validate(form_data: dict) -> tuple[list[float] | None, str | None]:
    """Parse and validate form/JSON inputs.

    Returns:
      (feature_list, None)  on success.
      (None, error_message) on failure.
    """
    values = []
    for key in FEATURE_ORDER:
        raw = form_data.get(key)
        if raw is None or str(raw).strip() == "":
            return None, f"Missing required field: {FIELD_LABELS[key]}"

        min_val, max_val, cast_fn, _ = FIELD_SPECS[key]
        try:
            val = cast_fn(raw)
        except (ValueError, TypeError):
            label = FIELD_LABELS[key]
            return None, f"Invalid value for {label}: \"{raw}\""

        if not (min_val <= val <= max_val):
            label = FIELD_LABELS[key]
            return None, (
                f"{label} must be between {min_val} and {max_val}. Got {val}."
            )

        values.append(val)

    return values, None


def _run_prediction(model, feature_values: list[float]) -> int:
    """Run model inference and return prediction (0 or 1)."""
    input_array = np.asarray(feature_values, dtype=float).reshape(1, -1)
    return int(model.predict(input_array)[0])


# ---------------------------------------------------------------------------
# App factory
# ---------------------------------------------------------------------------
def create_app() -> Flask:
    """Create and configure the Flask application."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.secret_key = os.environ.get("FLASK_SECRET_KEY", "heart-pred-dev-secret-key")

    _load_model(app)

    # ------------------------------------------------------------------
    # Routes
    # ------------------------------------------------------------------

    @app.route("/", methods=["GET", "HEAD"])
    def index():
        """Render the prediction form. Accepts HEAD for uptime monitoring."""
        if request.method == "HEAD":
            return "", 200
        return render_template("index.html")

    @app.route("/ping", methods=["GET", "HEAD"])
    def ping():
        """Uptime monitoring endpoint. Returns 200 OK."""
        return jsonify({"status": "healthy"}), 200

    @app.route("/predict", methods=["POST"])
    def predict():
        """Validate inputs, run prediction, redirect to result (PRG pattern)."""
        model = app.config["MODEL"]
        feature_values, error = _parse_and_validate(request.form)

        if error:
            return render_template("index.html", error=error, form_data=request.form)

        prediction = _run_prediction(model, feature_values)
        logger.info("Prediction: %d for inputs: %s", prediction, feature_values)

        # Store result and user inputs in session so /result can read them.
        session["prediction"] = prediction
        session["inputs"] = {key: request.form.get(key) for key in FEATURE_ORDER}
        session["timestamp"] = datetime.now(timezone.utc).isoformat()

        return redirect(url_for("result"))

    @app.route("/result", methods=["GET"])
    def result():
        """Render the prediction result page."""
        prediction = session.get("prediction")
        inputs = session.get("inputs")
        timestamp = session.get("timestamp", datetime.now(timezone.utc).isoformat())

        # Guard: if the user visits /result directly without a session.
        if prediction is None:
            return redirect(url_for("index"))

        label = "High Risk of Heart Disease" if prediction == 1 else "No Heart Disease Detected"
        risk = prediction == 1

        # Build a human-readable summary of inputs for display.
        summary = _build_input_summary(inputs)

        # Serialise prediction data for history.js to save to localStorage.
        prediction_data_json = json.dumps({
            "timestamp": timestamp,
            "prediction": prediction,
            "label": label,
            "inputs": inputs,
            "summary": summary,
        })

        return render_template(
            "result.html",
            prediction=prediction,
            label=label,
            risk=risk,
            summary=summary,
            prediction_data_json=prediction_data_json,
        )

    @app.route("/api/predict", methods=["POST"])
    def api_predict():
        """JSON API endpoint for programmatic access.

        Request body (JSON):
          {
            "age": 57, "sex": 1, "cp": 0, "trestbps": 130, "chol": 131,
            "fbs": 0, "restecg": 1, "thalach": 115, "exang": 1,
            "oldpeak": 1.2, "slope": 1, "ca": 1, "thal": 3
          }

        Response (JSON):
          {"prediction": 1, "label": "High Risk of Heart Disease"}
        """
        if not request.is_json:
            return jsonify({"error": "Content-Type must be application/json"}), 415

        data = request.get_json(silent=True) or {}
        feature_values, error = _parse_and_validate(data)

        if error:
            return jsonify({"error": error}), 400

        model = app.config["MODEL"]
        prediction = _run_prediction(model, feature_values)
        label = "High Risk of Heart Disease" if prediction == 1 else "No Heart Disease Detected"

        return jsonify({"prediction": prediction, "label": label})

    # ------------------------------------------------------------------
    # Error handlers
    # ------------------------------------------------------------------

    @app.errorhandler(404)
    def not_found(error):
        return render_template("error.html", code=404, message="Page not found."), 404

    @app.errorhandler(500)
    def server_error(error):
        return render_template(
            "error.html", code=500, message="An internal server error occurred."
        ), 500

    return app


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_OPTION_LABELS = {
    "sex":     {0: "Female", 1: "Male"},
    "cp":      {0: "Typical Angina", 1: "Atypical Angina",
                2: "Non-anginal Pain", 3: "Asymptomatic"},
    "fbs":     {0: "No", 1: "Yes"},
    "restecg": {0: "Normal", 1: "ST-T Wave Abnormality",
                2: "Left Ventricular Hypertrophy"},
    "exang":   {0: "No", 1: "Yes"},
    "slope":   {0: "Upsloping", 1: "Flat", 2: "Downsloping"},
    "thal":    {1: "Normal", 2: "Fixed Defect", 3: "Reversible Defect"},
}


def _build_input_summary(inputs: dict) -> list[dict]:
    """Build a list of {label, value} dicts for display on the result page."""
    summary = []
    for key in FEATURE_ORDER:
        raw = inputs.get(key, "")
        label = FIELD_LABELS[key]

        # Resolve human-readable value for categorical fields.
        if key in _OPTION_LABELS:
            try:
                val = _OPTION_LABELS[key].get(int(raw), raw)
            except (ValueError, TypeError):
                val = raw
        elif key == "oldpeak":
            try:
                val = f"{float(raw):.1f}"
            except (ValueError, TypeError):
                val = raw
        else:
            val = raw

        summary.append({"label": label, "value": val})

    return summary


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    flask_app = create_app()
    flask_app.run(debug=True, host="0.0.0.0", port=5000)
