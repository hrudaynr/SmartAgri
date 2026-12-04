import torch
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import confusion_matrix

from dataset import get_dataloaders
from model import create_model


DEVICE = torch.device("cpu")

MODEL_PATHS = {
    "Baseline": "models/best_model.pth",
    "Fine-tuned": "models/best_model_finetuned.pth"
}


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

    return model


def get_predictions(model, loader):

    actual = []
    predicted = []

    with torch.no_grad():

        for images, labels in loader:

            images = images.to(DEVICE)

            outputs = model(images)

            predictions = torch.argmax(outputs, dim=1)

            actual.extend(labels.numpy())
            predicted.extend(predictions.cpu().numpy())

    return actual, predicted


def main():

    print("Loading validation dataset...")

    _, val_loader, _, class_names = get_dataloaders()

    for name, path in MODEL_PATHS.items():

        print("\nEvaluating:", name)

        model = load_model(path)

        actual, predicted = get_predictions(
            model,
            val_loader
        )

        cm = confusion_matrix(
            actual,
            predicted,
            labels=list(range(len(class_names)))
        )

        plt.figure(figsize=(24, 20))

        sns.heatmap(
            cm,
            annot=False,
            cmap="Blues",
            xticklabels=class_names,
            yticklabels=class_names
        )

        plt.title(f"{name} Confusion Matrix")

        plt.xlabel("Predicted Disease")
        plt.ylabel("Actual Disease")

        plt.xticks(rotation=90, fontsize=7)
        plt.yticks(rotation=0, fontsize=7)

        plt.tight_layout()

        output = f"models/{name.lower()}_confusion_matrix.png"

        plt.savefig(output, dpi=200)

        plt.close()

        print("Saved:", output)

        del model


if __name__ == "__main__":
    main()