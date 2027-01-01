
from flask import Flask, render_template, request, jsonify
import pandas as pd
import pickle
from pathlib import Path

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "rainfall_model.pkl"
DATA_PATH = BASE_DIR / "dataset" / "rainfall.csv"

# Load trained model
with open(MODEL_PATH, "rb") as file:
    model = pickle.load(file)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/dashboard")
def dashboard():
    try:
        data = pd.read_csv(DATA_PATH)

        return jsonify({
            "total_records": len(data),
            "total_classes": int(data["Intensity"].nunique()),
            "distribution": data["Intensity"].value_counts().to_dict()
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500


@app.route("/api/predict", methods=["POST"])
def predict():
    try:
        values = request.get_json()

        rainfall = float(values["rainfall"])
        humidity = float(values["humidity"])
        temperature = float(values["temperature"])

        if not 0 <= rainfall <= 1000:
            return jsonify({"error": "Rainfall must be between 0 and 1000 mm."}), 400

        if not 0 <= humidity <= 100:
            return jsonify({"error": "Humidity must be between 0 and 100%."}), 400

        if not -50 <= temperature <= 60:
            return jsonify({"error": "Temperature must be between -50 and 60°C."}), 400

        input_data = pd.DataFrame({
            "Rainfall": [rainfall],
            "Humidity": [humidity],
            "Temperature": [temperature]
        })

        prediction = model.predict(input_data)[0]

        probabilities = {}

        if hasattr(model, "predict_proba"):
            result = model.predict_proba(input_data)[0]

            probabilities = {
                str(label): round(float(probability) * 100, 2)
                for label, probability in zip(model.classes_, result)
            }

        return jsonify({
            "prediction": str(prediction),
            "rainfall": rainfall,
            "humidity": humidity,
            "temperature": temperature,
            "probabilities": probabilities
        })

    except (ValueError, TypeError, KeyError):
        return jsonify({"error": "Please enter valid numerical values."}), 400

    except Exception as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
  app.run(debug=True, use_reloader=False)
