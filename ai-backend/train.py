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


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

BEST_MODEL_PATH = MODEL_DIR / "best_model.pth"
HISTORY_PATH = MODEL_DIR / "training_history.json"

EPOCHS = 5
LEARNING_RATE = 0.001

DEVICE = torch.device("cpu")

# Limit CPU threads to avoid excessive resource usage.
torch.set_num_threads(
    min(4, os.cpu_count() or 1)
)


# ==================================================
# TRAINING FUNCTION
# ==================================================

def train_one_epoch(
    model,
    train_loader,
    criterion,
    optimizer,
    epoch
):

    model.train()

    # Keep frozen feature extractor in evaluation mode.
    model.features.eval()

    running_loss = 0.0
    correct = 0
    total = 0

    progress = tqdm(
        train_loader,
        desc=f"Epoch {epoch} Training"
    )

    for images, labels in progress:

        images = images.to(DEVICE)
        labels = labels.to(DEVICE)

        # Clear previous gradients.
        optimizer.zero_grad()

        # Forward propagation.
        outputs = model(images)

        # Calculate loss.
        loss = criterion(outputs, labels)

        # Backpropagation.
        loss.backward()

        # Update trainable parameters.
        optimizer.step()

        # Calculate accuracy.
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

    epoch_accuracy = 100 * correct / total

    return epoch_loss, epoch_accuracy


# ==================================================
# VALIDATION FUNCTION
# ==================================================

def validate(
    model,
    val_loader,
    criterion
):

    model.eval()

    running_loss = 0.0
    correct = 0
    total = 0

    with torch.no_grad():

        progress = tqdm(
            val_loader,
            desc="Validation"
        )

        for images, labels in progress:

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


# ==================================================
# MAIN TRAINING PIPELINE
# ==================================================

def main():

    print("=" * 60)
    print("SMART AGRICULTURE AI - MODEL TRAINING")
    print("=" * 60)

    print("Device:", DEVICE)
    print("Epochs:", EPOCHS)
    print("Learning rate:", LEARNING_RATE)

    # --------------------------------------------------
    # LOAD DATA
    # --------------------------------------------------

    print("\nLoading datasets...")

    (
        train_loader,
        val_loader,
        test_loader,
        class_names
    ) = get_dataloaders()

    print("\nTraining images:", len(train_loader.dataset))
    print("Validation images:", len(val_loader.dataset))
    print("Test images:", len(test_loader.dataset))
    print("Classes:", len(class_names))

    # --------------------------------------------------
    # CREATE MODEL
    # --------------------------------------------------

    print("\nCreating MobileNetV3-Large...")

    model = create_model()

    model = model.to(DEVICE)

    # --------------------------------------------------
    # LOSS AND OPTIMIZER
    # --------------------------------------------------

    criterion = nn.CrossEntropyLoss()

    optimizer = optim.Adam(
        filter(
            lambda parameter: parameter.requires_grad,
            model.parameters()
        ),
        lr=LEARNING_RATE
    )

    # --------------------------------------------------
    # TRAINING HISTORY
    # --------------------------------------------------

    history = {
        "train_loss": [],
        "train_accuracy": [],
        "val_loss": [],
        "val_accuracy": []
    }

    best_accuracy = 0.0

    # --------------------------------------------------
    # TRAINING LOOP
    # --------------------------------------------------

    for epoch in range(1, EPOCHS + 1):

        print("\n" + "=" * 60)
        print(f"EPOCH {epoch}/{EPOCHS}")
        print("=" * 60)

        start_time = time.time()

        # Training
        train_loss, train_accuracy = train_one_epoch(
            model,
            train_loader,
            criterion,
            optimizer,
            epoch
        )

        # Validation
        val_loss, val_accuracy = validate(
            model,
            val_loader,
            criterion
        )

        epoch_time = time.time() - start_time

        # Record metrics.
        history["train_loss"].append(train_loss)
        history["train_accuracy"].append(train_accuracy)

        history["val_loss"].append(val_loss)
        history["val_accuracy"].append(val_accuracy)

        # Display results.
        print("\nEPOCH RESULTS")
        print("-" * 40)

        print(f"Training Loss:   {train_loss:.4f}")
        print(f"Training Accuracy: {train_accuracy:.2f}%")

        print(f"Validation Loss: {val_loss:.4f}")
        print(f"Validation Accuracy: {val_accuracy:.2f}%")

        print(f"Time Taken: {epoch_time / 60:.2f} minutes")

        # --------------------------------------------------
        # SAVE BEST MODEL
        # --------------------------------------------------

        if val_accuracy > best_accuracy:

            best_accuracy = val_accuracy

            checkpoint = {
                "epoch": epoch,
                "model_state_dict": model.state_dict(),
                "class_names": class_names,
                "num_classes": len(class_names),
                "image_size": 224,
                "best_val_accuracy": best_accuracy
            }

            torch.save(
                checkpoint,
                BEST_MODEL_PATH
            )

            print("\nBest model saved!")
            print(f"Best validation accuracy: {best_accuracy:.2f}%")

        # Save training history.
        with open(
            HISTORY_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                history,
                file,
                indent=4
            )

    # --------------------------------------------------
    # TRAINING COMPLETE
    # --------------------------------------------------

    print("\n" + "=" * 60)
    print("TRAINING COMPLETED")
    print("=" * 60)

    print(f"Best Validation Accuracy: {best_accuracy:.2f}%")

    print("Best model:", BEST_MODEL_PATH)
    print("Training history:", HISTORY_PATH)

    print("\nThe untouched test dataset has not been evaluated yet.")
    print("We will evaluate it separately after training.")


# ==================================================
# ENTRY POINT
# ==================================================

if __name__ == "__main__":
    main()