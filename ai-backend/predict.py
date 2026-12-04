import sys
import torch
import threading

from pathlib import Path
from PIL import Image
from torchvision import transforms

from model import create_model


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "best_model_finetuned.pth"

DEVICE = torch.device("cpu")

IMAGE_SIZE = 224

HIGH_CONFIDENCE = 80.0
MODERATE_CONFIDENCE = 60.0

# Reduce CPU thread usage
torch.set_num_threads(1)


# ==================================================
# GLOBAL MODEL CACHE
# ==================================================

model = None
class_names = None

model_lock = threading.Lock()


# ==================================================
# IMAGE TRANSFORMATION
# ==================================================

transform = transforms.Compose([

    transforms.Resize((256, 256)),

    transforms.CenterCrop(IMAGE_SIZE),

    transforms.ToTensor(),

    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )

])


# ==================================================
# LOAD MODEL ONLY WHEN REQUIRED
# ==================================================

def load_prediction_model():

    global model, class_names

    # Return cached model if already loaded
    if model is not None:

        return model, class_names

    with model_lock:

        # Double-check after acquiring lock
        if model is not None:

            return model, class_names

        if not MODEL_PATH.exists():

            raise FileNotFoundError(
                f"Trained model not found: {MODEL_PATH}"
            )

        print("Loading trained MobileNetV3-Large...")

        # Load checkpoint
        checkpoint = torch.load(
            MODEL_PATH,
            map_location=DEVICE,
            weights_only=True
        )

        loaded_class_names = checkpoint["class_names"]

        if len(loaded_class_names) != 38:

            raise ValueError(
                "Expected 38 classes, found "
                f"{len(loaded_class_names)}"
            )

        # Create architecture without downloading ImageNet weights
        loaded_model = create_model()

        loaded_model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        loaded_model.to(DEVICE)

        loaded_model.eval()

        # Cache model
        model = loaded_model
        class_names = loaded_class_names

        del checkpoint

        print("Trained model loaded successfully!")

        print("Architecture: MobileNetV3-Large")

        print("Number of classes:", len(class_names))

        return model, class_names


# ==================================================
# RESOLVE IMAGE PATH
# ==================================================

def resolve_image_path(image_path):

    image_path = Path(image_path)

    candidates = [

        image_path,

        BASE_DIR / image_path,

        BASE_DIR / "dataset" / "PlantVillage" / image_path,

        BASE_DIR / "dataset" / "PlantVillage" / "extracted" / image_path

    ]

    for candidate in candidates:

        if candidate.is_file():

            return candidate.resolve()

    raise FileNotFoundError(
        "Image not found. Checked:\n"
        + "\n".join(str(path) for path in candidates)
    )


# ==================================================
# CONFIDENCE ASSESSMENT
# ==================================================

def assess_confidence(confidence):

    if confidence >= HIGH_CONFIDENCE:

        return {
            "prediction_status": "high",
            "requires_confirmation": False,
            "message": (
                "The model has high confidence in this prediction. "
                "Visual confirmation is still recommended."
            )
        }

    elif confidence >= MODERATE_CONFIDENCE:

        return {
            "prediction_status": "moderate",
            "requires_confirmation": True,
            "message": (
                "The model has moderate confidence. "
                "Please verify the symptoms before taking action."
            )
        }

    else:

        return {
            "prediction_status": "low",
            "requires_confirmation": True,
            "message": (
                "The model has low confidence. "
                "Try uploading a clearer image and consult an "
                "agricultural expert before making decisions."
            )
        }


# ==================================================
# PREDICT DISEASE
# ==================================================

def predict_disease(image):

    # Load model only when prediction is requested
    prediction_model, prediction_classes = load_prediction_model()

    # ----------------------------------------------
    # LOAD IMAGE
    # ----------------------------------------------

    if isinstance(image, (str, Path)):

        image_path = resolve_image_path(image)

        with Image.open(image_path) as img:

            image = img.convert("RGB")

    else:

        image = image.convert("RGB")

    # ----------------------------------------------
    # PREPROCESS IMAGE
    # ----------------------------------------------

    input_tensor = transform(image)

    input_tensor = input_tensor.unsqueeze(0)

    input_tensor = input_tensor.to(DEVICE)

    # ----------------------------------------------
    # MODEL PREDICTION
    # ----------------------------------------------

    with torch.inference_mode():

        outputs = prediction_model(input_tensor)

        probabilities = torch.softmax(
            outputs,
            dim=1
        )

        top_probabilities, top_indices = torch.topk(
            probabilities,
            k=3,
            dim=1
        )

    # ----------------------------------------------
    # PROCESS TOP 3 PREDICTIONS
    # ----------------------------------------------

    predictions = []

    for probability, index in zip(
        top_probabilities[0],
        top_indices[0]
    ):

        class_name = prediction_classes[index.item()]

        plant_name, disease_name = class_name.split(
            "___",
            maxsplit=1
        )

        predictions.append({

            "class_name": class_name,

            "plant": plant_name,

            "disease": disease_name,

            "confidence": round(
                probability.item() * 100,
                6
            )

        })

    # ----------------------------------------------
    # ASSESS CONFIDENCE
    # ----------------------------------------------

    primary_prediction = predictions[0]

    confidence = primary_prediction["confidence"]

    confidence_assessment = assess_confidence(confidence)

    primary_prediction.update(confidence_assessment)

    # ----------------------------------------------
    # FINAL RESULT
    # ----------------------------------------------

    return {

        "success": True,

        "prediction": primary_prediction,

        "top_predictions": predictions

    }


# ==================================================
# DISPLAY PREDICTION
# ==================================================

def display_result(result):

    prediction = result["prediction"]

    print("\n" + "=" * 55)

    print("       SMART AGRICULTURE AI")

    print("       PLANT DISEASE DETECTION")

    print("=" * 55)

    print("\nPredicted Plant:")
    print(prediction["plant"])

    print("\nPredicted Disease:")
    print(prediction["disease"])

    print("\nConfidence:")
    print(f'{prediction["confidence"]}%')

    print("\nPrediction Status:")
    print(prediction["prediction_status"].upper())

    print("\nRequires Confirmation:")
    print(prediction["requires_confirmation"])

    print("\nAssessment:")
    print(prediction["message"])

    print("\n" + "-" * 55)

    print("TOP 3 PREDICTIONS")

    print("-" * 55)

    for i, item in enumerate(
        result["top_predictions"],
        start=1
    ):

        print(f"\n{i}. Plant: {item['plant']}")

        print(f"   Disease: {item['disease']}")

        print(f"   Confidence: {item['confidence']}%")

    print("\n" + "=" * 55)


# ==================================================
# MAIN FUNCTION
# ==================================================

if __name__ == "__main__":

    if len(sys.argv) < 2:

        print("\nUsage:")

        print('python predict.py "image_path"')

        sys.exit(1)

    image_path = sys.argv[1]

    try:

        print("\nInput image:", image_path)

        result = predict_disease(image_path)

        display_result(result)

    except Exception as error:

        print("\nPrediction failed!")

        print("Error:", error)

        sys.exit(1)