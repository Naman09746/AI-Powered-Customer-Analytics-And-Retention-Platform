import os
import pickle
import numpy as np
import xgboost as xgb
import logging
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
# ----------------- 1️⃣ Logging Setup -----------------
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# ----------------- 2️⃣ Load Model & Scaler -----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(os.getcwd(), "models", "churn_model.pkl")  # ✅ Correct
SCALER_PATH = os.path.join(os.getcwd(), "models", "scaler.pkl")  # ✅ Correct


def load_pickle(file_path):
    """Helper function to load a pickle file safely."""
    if not os.path.exists(file_path):
        logging.error(f"❌ File Not Found: {file_path}")
        raise FileNotFoundError(f"{file_path} not found.")
    with open(file_path, "rb") as file:
        return pickle.load(file)

try:
    model = load_pickle(MODEL_PATH)
    scaler = load_pickle(SCALER_PATH)
    logging.info("✅ Model & Scaler Loaded Successfully!")
except Exception as e:
    logging.error(f"❌ Error loading model/scaler: {e}")

# ----------------- 3️⃣ API Routes -----------------
@app.route("/")
def home():
    return "Customer Churn Prediction API is Running 🚀"

@app.route("/predict", methods=["POST"])
def predict():
    """Predict customer churn based on input features."""
    try:
        data = request.get_json()

        if "features" not in data:
            return jsonify({"error": "Missing 'features' key in request data."}), 400

        features = data["features"]

        # Define the expected number of features (replace 10 with your actual expected count)
        expected_feature_count = 10  # Change this number to match your model's feature count

        # Ensure features are in the correct format
        if not isinstance(features, list) or len(features) != expected_feature_count:
            return jsonify({"error": f"Invalid 'features' format. Expected a list of {expected_feature_count} elements."}), 400

        if not all(isinstance(x, (int, float)) for x in features):
            return jsonify({"error": "All features should be numeric."}), 400

        # Apply the same scaling as during training
        features_scaled = scaler.transform([features])

        # Predict churn probability
        prob = model.predict_proba(features_scaled)[:, 1][0]
        prediction = int(prob > 0.5)

        return jsonify({
            "churn_probability": float(prob),
            "churn_prediction": prediction
        })

    except Exception as e:
        logging.error(f"❌ Prediction Error: {e}")
        return jsonify({"error": str(e)}), 500

# ----------------- 4️⃣ Run API -----------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)

