import joblib
from pathlib import Path

# Resolve model path relative to this file
BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "crop_recommendation"
    / "best_crop_model.pkl"
)

# Load trained model once
model = joblib.load(MODEL_PATH)

# Feature importance
FEATURE_IMPORTANCE = sorted(
    zip(
        model.feature_names_in_,
        model.feature_importances_
    ),
    key=lambda item: item[1],
    reverse=True
)


def predict_crop(
    nitrogen,
    phosphorus,
    potassium,
    temperature,
    humidity,
    ph,
    rainfall
):

    input_data = [[
        nitrogen,
        phosphorus,
        potassium,
        temperature,
        humidity,
        ph,
        rainfall
    ]]

    # Predict crop
    prediction = model.predict(input_data)[0]

    # Get prediction scores
    probabilities = model.predict_proba(input_data)[0]

    # Sort top 3 predictions
    top_indices = probabilities.argsort()[::-1][:3]

    top_recommendations = []

    for index in top_indices:

        top_recommendations.append({
            "crop": str(model.classes_[index]),
            "score": round(
                float(probabilities[index]) * 100,
                2
            )
        })

    return {
        "recommended_crop": str(prediction),
        "prediction_score": round(
            float(max(probabilities)) * 100,
            2
        ),
        "top_recommendations": top_recommendations
    }


def get_feature_importance():

    return [
        {
            "feature": str(feature),
            "importance": round(float(importance), 4)
        }
        for feature, importance in FEATURE_IMPORTANCE
    ]