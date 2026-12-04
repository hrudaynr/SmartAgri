import json
from pathlib import Path
from collections import defaultdict, Counter

BASE = Path("dataset/PlantVillage")
PREPARED = BASE / "prepared"

with open(PREPARED / "train.json", encoding="utf-8") as f:
    train = json.load(f)

with open(PREPARED / "validation.json", encoding="utf-8") as f:
    validation = json.load(f)

with open(PREPARED / "test.json", encoding="utf-8") as f:
    test = json.load(f)

with open(BASE / "leaf_grouping" / "leaf-map.json", encoding="utf-8") as f:
    leaf_map = json.load(f)


def get_leaf_id(image_path):

    path = Path(image_path)
    identifier = path.name.replace("_final_masked", "")

    if "___" in identifier:
        identifier = identifier.split("___")[-1]

    identifier = identifier.split("copy")[0]

    for ext in [".jpg", ".JPG", ".png", ".PNG"]:
        identifier = identifier.replace(ext, "")

    identifier = identifier.strip()
    lookup = identifier.lower()

    if lookup in leaf_map:
        suggestions = leaf_map[lookup]

        if len(suggestions) == 1:
            return suggestions[0]

        for suggestion in suggestions:
            if path.parent.name in suggestion:
                return suggestion

    return f"fallback_{identifier}"


train_groups = defaultdict(list)
test_groups = defaultdict(list)

for path in train + validation:
    train_groups[get_leaf_id(path)].append(path)

for path in test:
    test_groups[get_leaf_id(path)].append(path)

overlaps = set(train_groups) & set(test_groups)

affected_train = []
affected_test = []

class_counts = Counter()

for group in overlaps:

    for path in train_groups[group]:
        affected_train.append(path)
        class_counts[Path(path).parent.name] += 1

    affected_test.extend(test_groups[group])

print("=" * 60)
print("OVERLAP SUMMARY")
print("=" * 60)

print("Overlapping groups:", len(overlaps))
print("Affected training images:", len(affected_train))
print("Affected testing images:", len(affected_test))

print("\nAffected training images by class:")

for class_name, count in sorted(class_counts.items()):
    print(f"{class_name}: {count}")

print("\nRemaining training images:", len(train) + len(validation) - len(affected_train))
print("Official test images:", len(test))