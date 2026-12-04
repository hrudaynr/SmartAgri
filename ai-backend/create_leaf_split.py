import json
import random
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path("dataset/PlantVillage")
PREPARED_DIR = BASE_DIR / "prepared"
LEAF_MAP_PATH = BASE_DIR / "leaf_grouping" / "leaf-map.json"

VALIDATION_RATIO = 0.15
RANDOM_SEED = 42

random.seed(RANDOM_SEED)

print("Loading dataset files...")

with open(PREPARED_DIR / "train.json", "r", encoding="utf-8") as f:
    original_train = json.load(f)

with open(PREPARED_DIR / "validation.json", "r", encoding="utf-8") as f:
    original_validation = json.load(f)

with open(PREPARED_DIR / "test.json", "r", encoding="utf-8") as f:
    official_test = json.load(f)

with open(LEAF_MAP_PATH, "r", encoding="utf-8") as f:
    leaf_map = json.load(f)

# Combine the existing training and validation data.
# Both originally came from the official training manifest.
all_training_paths = original_train + original_validation

print("Training pool:", len(all_training_paths))
print("Official test:", len(official_test))

# Extract metadata for each image.
records = []
mapped_count = 0
unmapped_count = 0

for image_path in all_training_paths:

    path = Path(image_path)

    class_name = path.parent.name

    image_identifier = path.name.replace("_final_masked", "")

    if "___" in image_identifier:
        image_identifier = image_identifier.split("___")[-1]

    image_identifier = image_identifier.split("copy")[0]
    image_identifier = path.with_name(image_identifier).stem.lower().strip()

    suggestions = leaf_map.get(image_identifier, [])

    matching_suggestion = next(
        (item for item in suggestions if item.split(":::")[0] == class_name),
        None
    )

    if matching_suggestion:
        leaf_id = matching_suggestion
        mapped_count += 1
    else:
        # Unknown images receive unique IDs.
        # This avoids accidentally grouping unrelated images.
        leaf_id = f"unmapped::{image_path}"
        unmapped_count += 1

    records.append({
        "path": image_path,
        "class": class_name,
        "leaf_id": leaf_id
    })

print("\nMetadata matching:")
print("Mapped images:", mapped_count)
print("Unmapped images:", unmapped_count)

# Group images by class and leaf identity.
class_groups = defaultdict(lambda: defaultdict(list))

for record in records:
    class_groups[record["class"]][record["leaf_id"]].append(record["path"])

new_train = []
new_validation = []

# Split whole leaf groups, never individual images.
for class_name, groups in class_groups.items():

    group_ids = list(groups.keys())
    random.shuffle(group_ids)

    if len(group_ids) <= 1:
        validation_group_count = 0
    else:
        validation_group_count = max(
            1,
            round(len(group_ids) * VALIDATION_RATIO)
        )
        validation_group_count = min(
            validation_group_count,
            len(group_ids) - 1
        )

    validation_ids = set(group_ids[:validation_group_count])

    for leaf_id, image_paths in groups.items():

        if leaf_id in validation_ids:
            new_validation.extend(image_paths)
        else:
            new_train.extend(image_paths)

# Shuffle final image lists.
random.shuffle(new_train)
random.shuffle(new_validation)

# Verify no mapped leaf group appears in both sets.
train_leaf_ids = {
    record["leaf_id"]
    for record in records
    if record["path"] in set(new_train)
}

validation_leaf_ids = {
    record["leaf_id"]
    for record in records
    if record["path"] in set(new_validation)
}

overlap = train_leaf_ids.intersection(validation_leaf_ids)

print("\nVerification:")
print("Training images:", len(new_train))
print("Validation images:", len(new_validation))
print("Leaf-group overlap:", len(overlap))

if overlap:
    raise RuntimeError("ERROR: Leaf leakage detected!")

# Save new files without overwriting the original dataset.
with open(PREPARED_DIR / "train_leaf_grouped.json", "w", encoding="utf-8") as f:
    json.dump(new_train, f, indent=2)

with open(PREPARED_DIR / "validation_leaf_grouped.json", "w", encoding="utf-8") as f:
    json.dump(new_validation, f, indent=2)

# Preserve the official test set unchanged.
with open(PREPARED_DIR / "test_leaf_grouped.json", "w", encoding="utf-8") as f:
    json.dump(official_test, f, indent=2)

print("\nNew dataset files created successfully!")
print("Original files have NOT been modified.")