import json
from pathlib import Path
from collections import Counter

BASE = Path("dataset/PlantVillage")

with open(BASE / "prepared/train.json", encoding="utf-8") as f:
    train = json.load(f)

with open(BASE / "prepared/validation.json", encoding="utf-8") as f:
    validation = json.load(f)

with open(BASE / "leaf_grouping/leaf-map.json", encoding="utf-8") as f:
    leaf_map = json.load(f)

all_paths = train + validation

dataset_classes = Counter(
    Path(image).parent.name for image in all_paths
)

metadata_classes = Counter()

for values in leaf_map.values():
    for value in values:
        class_name = value.split(":::")[0]
        metadata_classes[class_name] += 1

print("=" * 75)
print("CLASS-WISE METADATA COVERAGE")
print("=" * 75)

for class_name, total in sorted(dataset_classes.items()):

    mapped = metadata_classes.get(class_name, 0)

    print(
        f"{class_name}\n"
        f"  Dataset images: {total}\n"
        f"  Metadata records: {mapped}\n"
        f"  Status: {'AVAILABLE' if mapped else 'MISSING'}\n"
    )

print("\nTotal dataset classes:", len(dataset_classes))
print("Total metadata classes:", len(metadata_classes))