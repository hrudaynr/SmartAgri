
from pathlib import Path
from collections import Counter
from PIL import Image
import random
import json

# Directories
BASE_DIR = Path("dataset/PlantVillage")
IMAGE_DIR = BASE_DIR / "extracted"
SPLIT_DIR = BASE_DIR / "splits"
OUTPUT_DIR = BASE_DIR / "prepared"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

RANDOM_SEED = 42
VALIDATION_RATIO = 0.15

random.seed(RANDOM_SEED)


def load_manifest(filename):
    manifest = SPLIT_DIR / filename

    with open(manifest, "r", encoding="utf-8") as file:
        return [line.strip() for line in file if line.strip()]


def verify_images(entries, split_name):
    valid_entries = []
    missing = 0
    corrupted = 0

    print(f"\nChecking {split_name} images...")

    for index, entry in enumerate(entries):

        image_path = IMAGE_DIR / entry

        if not image_path.exists():
            missing += 1
            continue

        try:
            with Image.open(image_path) as image:
                image.verify()

            valid_entries.append(entry)

        except Exception:
            corrupted += 1

        if (index + 1) % 5000 == 0:
            print(f"Checked {index + 1}/{len(entries)}")

    print(f"Valid: {len(valid_entries)}")
    print(f"Missing: {missing}")
    print(f"Corrupted: {corrupted}")

    return valid_entries


# Load official splits
train_entries = load_manifest("color_train.txt")
test_entries = load_manifest("color_test.txt")

# Verify files
train_entries = verify_images(train_entries, "TRAIN")
test_entries = verify_images(test_entries, "TEST")

# Create validation split by class
class_entries = {}

for entry in train_entries:
    class_name = Path(entry).parent.name
    class_entries.setdefault(class_name, []).append(entry)

train_final = []
validation_final = []

for class_name, entries in class_entries.items():

    random.shuffle(entries)

    validation_count = max(
        1,
        round(len(entries) * VALIDATION_RATIO)
    )

    validation_final.extend(entries[:validation_count])
    train_final.extend(entries[validation_count:])

# Class information
classes = sorted(class_entries.keys())

metadata = {
    "classes": classes,
    "num_classes": len(classes),
    "train_images": len(train_final),
    "validation_images": len(validation_final),
    "test_images": len(test_entries),
    "image_directory": str(IMAGE_DIR)
}

# Save manifests
for name, entries in [
    ("train.json", train_final),
    ("validation.json", validation_final),
    ("test.json", test_entries)
]:
    with open(OUTPUT_DIR / name, "w", encoding="utf-8") as file:
        json.dump(entries, file, indent=2)

with open(OUTPUT_DIR / "metadata.json", "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=2)

print("\n" + "=" * 50)
print("DATASET PREPARATION COMPLETE")
print("=" * 50)

print("Classes:", len(classes))
print("Training:", len(train_final))
print("Validation:", len(validation_final))
print("Testing:", len(test_entries))

print("\nClass distribution:")

for name, count in sorted(
    Counter(Path(x).parent.name for x in train_final).items()
):
    print(f"{name}: {count}")

print("\nSaved in:", OUTPUT_DIR.resolve())
