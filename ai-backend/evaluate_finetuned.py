import torch
import json
from pathlib import Path

from tqdm import tqdm

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

from dataset import get_dataloaders
from model import create_model


DEVICE = torch.device("cpu")

MODEL_PATH = Path("models/best_model_finetuned.pth")

OUTPUT_DIR = Path("models/finetuned_evaluation")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():

    print("=" * 60)
    print("FINE-TUNED MODEL - FINAL TEST EVALUATION")
    print("=" * 60)

    _, _, test_loader, class_names = get_dataloaders()

    checkpoint = torch.load(
        MODEL_PATH,
        map_location=DEVICE,
        weights_only=False
    )

    model = create_model()

    if checkpoint["class_names"] != class_names:
        raise ValueError("Class mapping mismatch!")

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model.to(DEVICE)
    model.eval()

    actual = []
    predicted = []

    with torch.no_grad():

        for images, labels in tqdm(
            test_loader,
            desc="Testing"
        ):

            images = images.to(DEVICE)

            outputs = model(images)

            predictions = torch.argmax(outputs, dim=1)

            actual.extend(labels.numpy())
            predicted.extend(predictions.cpu().numpy())

    accuracy = accuracy_score(actual, predicted)

    report = classification_report(
        actual,
        predicted,
        target_names=class_names,
        output_dict=True,
        zero_division=0
    )

    cm = confusion_matrix(
        actual,
        predicted,
        labels=list(range(len(class_names)))
    )

    print("\nFINAL TEST ACCURACY:")
    print(f"{accuracy * 100:.2f}%")

    print("\nCLASSIFICATION REPORT:")

    print(
        classification_report(
            actual,
            predicted,
            target_names=class_names,
            zero_division=0
        )
    )

    results = {
        "accuracy": accuracy,
        "correct": int(
            sum(a == p for a, p in zip(actual, predicted))
        ),
        "total": len(actual),
        "classification_report": report,
        "confusion_matrix": cm.tolist()
    }

    with open(
        OUTPUT_DIR / "test_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(results, file, indent=4)

    print("\nResults saved successfully!")

    print("Output:", OUTPUT_DIR)


if __name__ == "__main__":
    main()