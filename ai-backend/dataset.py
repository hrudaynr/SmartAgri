import json
import random
from pathlib import Path

import torch
from torch.utils.data import Dataset, DataLoader
from PIL import Image

from torchvision import transforms


# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "dataset" / "PlantVillage"
PREPARED_DIR = DATASET_DIR / "prepared"

TRAIN_JSON = PREPARED_DIR / "train_final.json"
VAL_JSON = PREPARED_DIR / "validation_final.json"
TEST_JSON = PREPARED_DIR / "test_final.json"

IMAGE_SIZE = 224
BATCH_SIZE = 8
NUM_WORKERS = 0


# ==================================================
# IMAGE PATH RESOLUTION
# ==================================================

def resolve_image_path(image_path):

    path = Path(image_path)

    candidates = [
        path,
        DATASET_DIR / path,
        DATASET_DIR / "extracted" / path,
    ]

    for candidate in candidates:
        if candidate.is_file():
            return candidate

    raise FileNotFoundError(
        f"Image not found: {image_path}"
    )


# ==================================================
# LOAD CLASS MAPPING
# ==================================================

def load_class_mapping():

    all_paths = []

    for json_file in [TRAIN_JSON, VAL_JSON, TEST_JSON]:

        with open(json_file, "r", encoding="utf-8") as file:
            all_paths.extend(json.load(file))

    class_names = sorted({
        Path(path).parent.name
        for path in all_paths
    })

    class_to_idx = {
        class_name: index
        for index, class_name in enumerate(class_names)
    }

    print(f"Total classes: {len(class_names)}")

    return class_names, class_to_idx


# ==================================================
# IMAGE TRANSFORMATIONS
# ==================================================

def get_transforms(training=True):

    if training:

        return transforms.Compose([

            transforms.Resize((256, 256)),

            transforms.RandomResizedCrop(
                IMAGE_SIZE,
                scale=(0.85, 1.0)
            ),

            transforms.RandomHorizontalFlip(p=0.5),

            transforms.ColorJitter(
                brightness=0.15,
                contrast=0.15,
                saturation=0.10
            ),

            transforms.ToTensor(),

            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])

    return transforms.Compose([

        transforms.Resize((256, 256)),

        transforms.CenterCrop(IMAGE_SIZE),

        transforms.ToTensor(),

        transforms.Normalize(
            mean=[0.485, 0.456, 0.406],
            std=[0.229, 0.224, 0.225]
        )
    ])


# ==================================================
# PLANTVILLAGE DATASET
# ==================================================

class PlantVillageDataset(Dataset):

    def __init__(
        self,
        json_file,
        class_to_idx,
        training=False
    ):

        with open(json_file, "r", encoding="utf-8") as file:
            self.image_paths = json.load(file)

        self.class_to_idx = class_to_idx

        self.transform = get_transforms(training)

    def __len__(self):
        return len(self.image_paths)

    def __getitem__(self, index):

        image_path = self.image_paths[index]

        full_path = resolve_image_path(image_path)

        class_name = Path(image_path).parent.name

        label = self.class_to_idx[class_name]

        try:
            image = Image.open(full_path).convert("RGB")

            image = self.transform(image)

        except Exception as error:

            raise RuntimeError(
                f"Failed to load image: {full_path}"
            ) from error

        return image, label


# ==================================================
# CREATE DATALOADERS
# ==================================================

def get_dataloaders():

    class_names, class_to_idx = load_class_mapping()

    train_dataset = PlantVillageDataset(
        TRAIN_JSON,
        class_to_idx,
        training=True
    )

    val_dataset = PlantVillageDataset(
        VAL_JSON,
        class_to_idx,
        training=False
    )

    test_dataset = PlantVillageDataset(
        TEST_JSON,
        class_to_idx,
        training=False
    )

    train_loader = DataLoader(
        train_dataset,
        batch_size=BATCH_SIZE,
        shuffle=True,
        num_workers=NUM_WORKERS
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=NUM_WORKERS
    )

    test_loader = DataLoader(
        test_dataset,
        batch_size=BATCH_SIZE,
        shuffle=False,
        num_workers=NUM_WORKERS
    )

    return (
        train_loader,
        val_loader,
        test_loader,
        class_names
    )


# ==================================================
# TEST DATASET LOADER
# ==================================================

if __name__ == "__main__":

    print("=" * 55)
    print("SMART AGRICULTURE AI - DATASET TEST")
    print("=" * 55)

    train_loader, val_loader, test_loader, class_names = (
        get_dataloaders()
    )

    print("\nDataset sizes:")
    print("Training:", len(train_loader.dataset))
    print("Validation:", len(val_loader.dataset))
    print("Testing:", len(test_loader.dataset))

    print("\nLoading one training batch...")

    images, labels = next(iter(train_loader))

    print("Image batch shape:", images.shape)
    print("Label batch shape:", labels.shape)

    print("\nSample labels:")

    for label in labels[:5]:
        print(class_names[label.item()])

    print("\nDataset loader working successfully!")