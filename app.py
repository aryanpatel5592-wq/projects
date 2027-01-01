from pathlib import Path
import pickle
import webbrowser
from threading import Timer

import pandas as pd
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "rainfall_model.pkl"
DATA_PATH = BASE_DIR / "dataset" / "rainfall.csv"

FEATURES = ["Rainfall", "Humidity", "Temperature"]

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model file not found: {MODEL_PATH}")

with MODEL_PATH.open("rb") as model_file:
    model = pickle.load(model_file)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "model_loaded": model is not None})


@app.route("/api/dashboard")
def dashboard():
    try:
        data = pd.read_csv(DATA_PATH)
        required = FEATURES + ["Intensity"]
        missing = [column for column in required if column not in data.columns]
        if missing:
            return jsonify({"error": "Dataset is missing columns: " + ", ".join(missing)}), 500

        counts = data["Intensity"].dropna().astype(str).value_counts().to_dict()
        return jsonify({
            "total_records": int(len(data)),
            "total_classes": int(data["Intensity"].nunique()),
            "distribution": counts
        })
    except Exception as error:
        app.logger.exception("Dashboard data could not be loaded")
        return jsonify({"error": f"Dashboard data could not be loaded: {error}"}), 500


@app.route("/api/predict", methods=["POST"])
def predict():
    values = request.get_json(silent=True)
    if not isinstance(values, dict):
        return jsonify({"error": "Send the input as valid JSON."}), 400

    try:
        rainfall = float(values["rainfall"])
        humidity = float(values["humidity"])
        temperature = float(values["temperature"])
    except (KeyError, TypeError, ValueError):
        return jsonify({"error": "Enter valid numbers for all three weather fields."}), 400

    if not all(pd.notna(value) for value in (rainfall, humidity, temperature)):
        return jsonify({"error": "Values must be finite numbers."}), 400
    if not 0 <= rainfall <= 1000:
        return jsonify({"error": "Rainfall must be between 0 and 1000 mm."}), 400
    if not 0 <= humidity <= 100:
        return jsonify({"error": "Humidity must be between 0 and 100%."}), 400
    if not -50 <= temperature <= 60:
        return jsonify({"error": "Temperature must be between -50 and 60 °C."}), 400

    try:
        input_data = pd.DataFrame(
            [[rainfall, humidity, temperature]],
            columns=FEATURES
        )
        prediction = str(model.predict(input_data)[0])

        probabilities = {}
        if hasattr(model, "predict_proba"):
            scores = model.predict_proba(input_data)[0]
            probabilities = {
                str(label): round(float(score) * 100, 2)
                for label, score in zip(model.classes_, scores)
            }

        return jsonify({
            "prediction": prediction,
            "rainfall": rainfall,
            "humidity": humidity,
            "temperature": temperature,
            "probabilities": probabilities
        })
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Prediction could not be completed. Check that the saved model matches the project environment."}), 500


if __name__ == "__main__":
    print("\n" + "=" * 56)
    print("       RAINFALL INTENSITY CLASSIFICATION")
    print("=" * 56)
    print("  Open your browser: http://127.0.0.1:5000")
    print("  Health check:      http://127.0.0.1:5000/api/health")
    print("=" * 56 + "\n")
    url = "http://127.0.0.1:5000"
    Timer(1.5, lambda: webbrowser.open_new(url)).start()
    app.run(host="127.0.0.1", port=5000, debug=False)
