
import json
from pathlib import Path
from collections import Counter

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "dataset" / "PlantVillage" / "prepared"

FILES = {
    "Training": "train_final.json",
    "Validation": "validation_final.json",
    "Testing": "test_final.json"
}

# ==========================================
# ANALYZE CLASS DISTRIBUTION
# ==========================================

all_counts = {}

for split_name, filename in FILES.items():

    file_path = DATASET_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        image_paths = json.load(file)

    class_counts = Counter(
        Path(image_path).parent.name
        for image_path in image_paths
    )

    all_counts[split_name] = class_counts

# ==========================================
# DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 110)
print("SMART AGRICULTURE AI - CLASS DISTRIBUTION")
print("=" * 110)

print(
    f"{'CLASS NAME':60}"
    f"{'TRAIN':>12}"
    f"{'VALIDATION':>14}"
    f"{'TEST':>10}"
    f"{'TOTAL':>10}"
)

print("-" * 110)

for class_name in sorted(all_counts["Training"]):

    train = all_counts["Training"][class_name]
    val = all_counts["Validation"][class_name]
    test = all_counts["Testing"][class_name]

    total = train + val + test

    print(
        f"{class_name:60}"
        f"{train:>12}"
        f"{val:>14}"
        f"{test:>10}"
        f"{total:>10}"
    )

# ==========================================
# FOCUS ON CORN DISEASES
# ==========================================

print("\n" + "=" * 85)
print("CORN DISEASE DISTRIBUTION ANALYSIS")
print("=" * 85)

corn_classes = [
    name for name in all_counts["Training"]
    if name.startswith("Corn_(maize)")
]

for class_name in sorted(corn_classes):

    print(f"\n{class_name}")

    for split_name in FILES:

        count = all_counts[split_name][class_name]

        print(f"  {split_name}: {count}")

# ==========================================
# SAVE RESULTS
# ==========================================

results = {}

for class_name in sorted(all_counts["Training"]):

    results[class_name] = {
        "training": all_counts["Training"][class_name],
        "validation": all_counts["Validation"][class_name],
        "testing": all_counts["Testing"][class_name]
    }

output_file = DATASET_DIR / "class_distribution.json"

with open(output_file, "w", encoding="utf-8") as file:
    json.dump(results, file, indent=4)

print("\nAnalysis completed!")
print("Saved:", output_file)
