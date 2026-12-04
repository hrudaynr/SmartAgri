import torch
from tqdm import tqdm
from sklearn.metrics import (
    accuracy_score,
    precision_recall_fscore_support,
    classification_report
)

from dataset import get_dataloaders
from model import create_model


DEVICE = torch.device("cpu")

BASELINE_PATH = "models/best_model.pth"
FINETUNED_PATH = "models/best_model_finetuned.pth"


def load_model(path):

    checkpoint = torch.load(
        path,
        map_location=DEVICE,
        weights_only=False
    )

    model = create_model()

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    model.to(DEVICE)
    model.eval()

    return model, checkpoint["class_names"]


def evaluate(model, loader):

    actual = []
    predicted = []

    model.eval()

    with torch.no_grad():

        for images, labels in tqdm(loader):

            images = images.to(DEVICE)

            outputs = model(images)

            predictions = torch.argmax(outputs, dim=1)

            actual.extend(labels.numpy())
            predicted.extend(predictions.cpu().numpy())

    return actual, predicted


def main():

    print("Loading validation dataset...")

    _, val_loader, _, class_names = get_dataloaders()

    models = {
        "Baseline": BASELINE_PATH,
        "Fine-tuned": FINETUNED_PATH
    }

    results = {}

    for name, path in models.items():

        print("\nEvaluating:", name)

        model, checkpoint_classes = load_model(path)

        if checkpoint_classes != class_names:
            raise ValueError("Class mapping mismatch!")

        actual, predicted = evaluate(
            model,
            val_loader
        )

        accuracy = accuracy_score(
            actual,
            predicted
        )

        precision, recall, f1, _ = (
            precision_recall_fscore_support(
                actual,
                predicted,
                average="macro",
                zero_division=0
            )
        )

        results[name] = {
            "accuracy": accuracy * 100,
            "precision": precision * 100,
            "recall": recall * 100,
            "f1": f1 * 100
        }

        print("\nClassification Report:")

        print(
            classification_report(
                actual,
                predicted,
                target_names=class_names,
                zero_division=0
            )
        )

        del model

    print("\n========== MODEL COMPARISON ==========")

    for name, metrics in results.items():

        print(f"\n{name}")

        for metric, value in metrics.items():

            print(f"{metric}: {value:.2f}%")

    print("\n======================================")


if __name__ == "__main__":
    main()