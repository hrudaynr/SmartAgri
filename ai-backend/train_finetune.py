import json
import time
import os
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim

from tqdm import tqdm

from dataset import get_dataloaders
from model import create_model


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_DIR = BASE_DIR / "models"

ORIGINAL_MODEL = MODEL_DIR / "best_model.pth"

FINETUNED_MODEL = MODEL_DIR / "best_model_finetuned.pth"

HISTORY_PATH = MODEL_DIR / "finetune_history.json"

EPOCHS = 8

BACKBONE_LR = 0.00001

CLASSIFIER_LR = 0.0001

DEVICE = torch.device("cpu")

torch.set_num_threads(min(4, os.cpu_count() or 1))


# ==========================================
# LOAD PREVIOUSLY TRAINED MODEL
# ==========================================

def load_finetune_model():

    print("\nLoading original trained model...")

    if not ORIGINAL_MODEL.exists():
        raise FileNotFoundError(
            f"Original model not found: {ORIGINAL_MODEL}"
        )

    checkpoint = torch.load(
        ORIGINAL_MODEL,
        map_location=DEVICE,
        weights_only=False
    )

    model = create_model()

    model.load_state_dict(
        checkpoint["model_state_dict"]
    )

    print("Original model weights loaded!")

    # Freeze every feature extractor layer.
    for parameter in model.features.parameters():
        parameter.requires_grad = False

    # Unfreeze final three feature extractor layers.
    for layer in range(14, 17):

        for parameter in model.features[layer].parameters():
            parameter.requires_grad = True

    # Keep classifier trainable.
    for parameter in model.classifier.parameters():
        parameter.requires_grad = True

    model = model.to(DEVICE)

    print("\nFine-tuning configuration:")

    print("Frozen feature layers: 0-13")
    print("Trainable feature layers: 14-16")
    print("Trainable classifier: Yes")

    return model, checkpoint["class_names"]


# ==========================================
# TRAIN ONE EPOCH
# ==========================================

def train_one_epoch(
    model,
    train_loader,
    criterion,
    optimizer,
    epoch
):

    model.train()

    # Keep BatchNorm layers in evaluation mode.
    model.features.eval()

    running_loss = 0.0
    correct = 0
    total = 0

    progress = tqdm(
        train_loader,
        desc=f"Fine-tuning Epoch {epoch}"
    )

    for images, labels in progress:

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        optimizer.zero_grad()

        outputs = model(images)

        loss = criterion(outputs, labels)

        loss.backward()

        optimizer.step()

        _, predicted = torch.max(outputs, 1)

        total += labels.size(0)

        correct += (
            predicted == labels
        ).sum().item()

        running_loss += loss.item()

        progress.set_postfix({
            "loss": f"{loss.item():.4f}"
        })

    epoch_loss = running_loss / len(train_loader)

    accuracy = 100 * correct / total

    return epoch_loss, accuracy


# ==========================================
# VALIDATION
# ==========================================

def validate(model, val_loader, criterion):

    model.eval()

    running_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():

        for images, labels in tqdm(
            val_loader,
            desc="Validation"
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

            running_loss += loss.item()

    val_loss = running_loss / len(val_loader)

    val_accuracy = 100 * correct / total

    return val_loss, val_accuracy


# ==========================================
# MAIN
# ==========================================

def main():

    print("=" * 60)
    print("SMART AGRICULTURE AI - PARTIAL FINE-TUNING")
    print("=" * 60)

    print("Device:", DEVICE)
    print("Epochs:", EPOCHS)

    print("Backbone learning rate:", BACKBONE_LR)
    print("Classifier learning rate:", CLASSIFIER_LR)

    # Load datasets.
    print("\nLoading datasets...")

    (
        train_loader,
        val_loader,
        test_loader,
        class_names
    ) = get_dataloaders()

    print("Training:", len(train_loader.dataset))
    print("Validation:", len(val_loader.dataset))

    # Load existing trained model.
    model, checkpoint_classes = load_finetune_model()

    if class_names != checkpoint_classes:
        raise ValueError(
            "Dataset class order does not match original checkpoint!"
        )

    # Loss function.
    criterion = nn.CrossEntropyLoss()

    # Separate learning rates.
    optimizer = optim.Adam([
        {
            "params": [
                p for p in model.features.parameters()
                if p.requires_grad
            ],
            "lr": BACKBONE_LR
        },
        {
            "params": [
                p for p in model.classifier.parameters()
                if p.requires_grad
            ],
            "lr": CLASSIFIER_LR
        }
    ])

    # Training history.
    history = {
        "train_loss": [],
        "train_accuracy": [],
        "val_loss": [],
        "val_accuracy": []
    }

    best_accuracy = 0.0

    # Training loop.
    for epoch in range(1, EPOCHS + 1):

        print("\n" + "=" * 60)
        print(f"EPOCH {epoch}/{EPOCHS}")
        print("=" * 60)

        start_time = time.time()

        train_loss, train_accuracy = train_one_epoch(
            model,
            train_loader,
            criterion,
            optimizer,
            epoch
        )

        val_loss, val_accuracy = validate(
            model,
            val_loader,
            criterion
        )

        elapsed = time.time() - start_time

        history["train_loss"].append(train_loss)
        history["train_accuracy"].append(train_accuracy)

        history["val_loss"].append(val_loss)
        history["val_accuracy"].append(val_accuracy)

        print("\nRESULTS")

        print(f"Training Loss: {train_loss:.4f}")
        print(f"Training Accuracy: {train_accuracy:.2f}%")

        print(f"Validation Loss: {val_loss:.4f}")
        print(f"Validation Accuracy: {val_accuracy:.2f}%")

        print(f"Time: {elapsed / 60:.2f} minutes")

        # Save best fine-tuned model.
        if val_accuracy > best_accuracy:

            best_accuracy = val_accuracy

            torch.save({

                "model_state_dict": model.state_dict(),

                "class_names": class_names,

                "num_classes": len(class_names),

                "image_size": 224,

                "best_val_accuracy": best_accuracy,

                "fine_tuned_layers": [14, 15, 16]

            }, FINETUNED_MODEL)

            print("\nNew best fine-tuned model saved!")

        # Save history.
        with open(
            HISTORY_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(history, file, indent=4)

    print("\n" + "=" * 60)
    print("FINE-TUNING COMPLETED")
    print("=" * 60)

    print(f"Best validation accuracy: {best_accuracy:.2f}%")

    print("Model:", FINETUNED_MODEL)

    print("History:", HISTORY_PATH)

    print("\nOriginal model remains unchanged.")

    print("Test dataset has not been evaluated.")


if __name__ == "__main__":
    main()