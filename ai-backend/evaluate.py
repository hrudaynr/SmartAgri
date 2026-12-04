
import json
from pathlib import Path

import torch
import torch.nn as nn

import matplotlib.pyplot as plt
import seaborn as sns

from tqdm import tqdm
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from dataset import get_dataloaders
from model import create_model


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_PATH = BASE_DIR / "models" / "best_model.pth"

OUTPUT_DIR = BASE_DIR / "models" / "evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DEVICE = torch.device("cpu")


# ==========================================
# LOAD MODEL
# ==========================================

print("=" * 60)
print("SMART AGRICULTURE AI - MODEL EVALUATION")
print("=" * 60)

checkpoint = torch.load(
    MODEL_PATH,
    map_location=DEVICE,
    weights_only=False
)

class_names = checkpoint["class_names"]

model = create_model()

model.load_state_dict(
    checkpoint["model_state_dict"]
)

model = model.to(DEVICE)

model.eval()

print("\nLoaded best model.")
print(
    "Best validation accuracy:",
    checkpoint["best_val_accuracy"]
)


# ==========================================
# LOAD TEST DATASET
# ==========================================

_, _, test_loader, dataset_classes = get_dataloaders()

if class_names != dataset_classes:
    raise RuntimeError("Class mapping mismatch!")

print("\nTest images:", len(test_loader.dataset))


# ==========================================
# PREDICTION
# ==========================================

all_predictions = []
all_labels = []

correct = 0
total = 0

criterion = nn.CrossEntropyLoss()

total_loss = 0.0

with torch.no_grad():

    for images, labels in tqdm(
        test_loader,
        desc="Evaluating"
    ):

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        outputs = model(images)

        loss = criterion(outputs, labels)

        _, predicted = torch.max(outputs, 1)

        total += labels.size(0)

        correct += (
            predicted == labels
        ).sum().item()

        total_loss += loss.item()

        all_predictions.extend(
            predicted.cpu().numpy()
        )

        all_labels.extend(
            labels.cpu().numpy()
        )


# ==========================================
# METRICS
# ==========================================

accuracy = accuracy_score(
    all_labels,
    all_predictions
)

average_loss = total_loss / len(test_loader)

print("\n" + "=" * 60)
print("TEST RESULTS")
print("=" * 60)

print(f"Test Accuracy: {accuracy * 100:.2f}%")
print(f"Test Loss: {average_loss:.4f}")

print(f"Correct Predictions: {correct}")
print(f"Incorrect Predictions: {total - correct}")
print(f"Total Images: {total}")


# ==========================================
# CLASSIFICATION REPORT
# ==========================================

report = classification_report(
    all_labels,
    all_predictions,
    labels=list(range(len(class_names))),
    target_names=class_names,
    output_dict=True,
    zero_division=0
)

print("\nCLASSIFICATION REPORT")
print("-" * 60)

print(
    classification_report(
        all_labels,
        all_predictions,
        labels=list(range(len(class_names))),
        target_names=class_names,
        zero_division=0
    )
)


# SAVE CLASSIFICATION REPORT

with open(
    OUTPUT_DIR / "classification_report.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(report, file, indent=4)


# ==========================================
# CONFUSION MATRIX
# ==========================================

cm = confusion_matrix(
    all_labels,
    all_predictions,
    labels=list(range(len(class_names)))
)


# ==========================================
# TOP 20 MISCLASSIFICATIONS
# ==========================================

errors = []

for actual_idx in range(len(class_names)):

    for predicted_idx in range(len(class_names)):

        if actual_idx != predicted_idx:

            count = int(
                cm[actual_idx][predicted_idx]
            )

            if count > 0:

                errors.append({
                    "actual": class_names[actual_idx],
                    "predicted": class_names[predicted_idx],
                    "count": count
                })


# Sort by highest error count

errors.sort(
    key=lambda x: x["count"],
    reverse=True
)


# PRINT TOP 20 ERRORS

print("\n" + "=" * 100)
print("TOP 20 MISCLASSIFICATIONS")
print("=" * 100)

print(
    f"{'ACTUAL DISEASE':55} "
    f"{'PREDICTED DISEASE':35} "
    f"{'COUNT':>8}"
)

print("-" * 105)

for error in errors[:20]:

    print(
        f"{error['actual']:55} "
        f"{error['predicted']:35} "
        f"{error['count']:>8}"
    )


total_errors = sum(
    error["count"] for error in errors
)

print("\nTotal misclassifications:", total_errors)


# SAVE ALL MISCLASSIFICATIONS

with open(
    OUTPUT_DIR / "top_misclassifications.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(errors, file, indent=4)


# ==========================================
# CONFUSION MATRIX VISUALIZATION
# ==========================================

plt.figure(figsize=(24, 20))

sns.heatmap(
    cm,
    cmap="Greens",
    xticklabels=class_names,
    yticklabels=class_names
)

plt.title(
    "Plant Disease Detection - Confusion Matrix"
)

plt.xlabel("Predicted Class")
plt.ylabel("Actual Class")

plt.xticks(rotation=90, fontsize=7)
plt.yticks(rotation=0, fontsize=7)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "confusion_matrix.png",
    dpi=200
)

plt.close()


# ==========================================
# SAVE FINAL METRICS
# ==========================================

metrics = {
    "test_accuracy": accuracy * 100,
    "test_loss": average_loss,
    "correct_predictions": correct,
    "incorrect_predictions": total - correct,
    "total_images": total
}

with open(
    OUTPUT_DIR / "test_metrics.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(metrics, file, indent=4)


# ==========================================
# COMPLETION
# ==========================================

print("\n" + "=" * 60)
print("EVALUATION COMPLETED SUCCESSFULLY")
print("=" * 60)

print("\nResults saved inside:")
print(OUTPUT_DIR)

print("\nGenerated files:")
print("1. classification_report.json")
print("2. confusion_matrix.png")
print("3. test_metrics.json")
print("4. top_misclassifications.json")
