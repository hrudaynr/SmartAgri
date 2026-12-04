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

print("Loading dataset...")

with open(PREPARED_DIR / "train.json", encoding="utf-8") as f:
    train_paths = json.load(f)

with open(PREPARED_DIR / "validation.json", encoding="utf-8") as f:
    validation_paths = json.load(f)

with open(PREPARED_DIR / "test.json", encoding="utf-8") as f:
    test_paths = json.load(f)

with open(LEAF_MAP_PATH, encoding="utf-8") as f:
    leaf_map = json.load(f)

# Combine the original training and validation portions.
training_pool = train_paths + validation_paths

print("Training pool:", len(training_pool))
print("Official test:", len(test_paths))


def get_leaf_id(image_path):

    path = Path(image_path)

    class_name = path.parent.name
    file_name = path.name

    # Reproduce the official loader's normalization.
    image_identifier = file_name.replace("_final_masked", "")

    if "___" in image_identifier:
        image_identifier = image_identifier.split("___")[-1]

    image_identifier = image_identifier.split("copy")[0]

    for extension in [".jpg", ".JPG", ".png", ".PNG"]:
        image_identifier = image_identifier.replace(extension, "")

    image_identifier = image_identifier.strip()

    lookup_key = image_identifier.lower().strip()

    leaf_id = None

    if lookup_key in leaf_map:

        suggestions = leaf_map[lookup_key]

        if len(suggestions) == 1:

            leaf_id = suggestions[0]

        else:

            for suggestion in suggestions:

                if class_name in suggestion:
                    leaf_id = suggestion
                    break

            if leaf_id is None:
                leaf_id = f"fallback_{image_identifier}"

    else:

        leaf_id = f"fallback_{image_identifier}"

    return leaf_id


print("\nIdentifying leaf groups...")

records = []
metadata_count = 0
fallback_count = 0

for image_path in training_pool:

    leaf_id = get_leaf_id(image_path)

    if leaf_id.startswith("fallback_"):
        fallback_count += 1
    else:
        metadata_count += 1

    records.append({
        "path": image_path,
        "class": Path(image_path).parent.name,
        "leaf_id": leaf_id
    })


print("\nLeaf identification:")
print("Metadata matched:", metadata_count)
print("Fallback identifiers:", fallback_count)
print("Total:", len(records))


# Identify leaf groups in the official test set.
test_leaf_ids = {
    get_leaf_id(path)
    for path in test_paths
}

train_leaf_ids = {
    record["leaf_id"]
    for record in records
}

official_overlap = train_leaf_ids.intersection(test_leaf_ids)

print("\nOfficial train/test verification:")
print("Shared leaf groups:", len(official_overlap))

if official_overlap:

    print("\nExamples of overlapping groups:")

    for leaf_id in list(official_overlap)[:10]:
        print(leaf_id)

    raise RuntimeError(
        "Train/test leaf overlap detected. "
        "Investigate before creating validation data."
    )


# Group images by class and leaf ID.
class_groups = defaultdict(lambda: defaultdict(list))

for record in records:

    class_groups[record["class"]][record["leaf_id"]].append(
        record["path"]
    )


# Assign each leaf group to exactly one split.
# This global assignment prevents the same ID entering both sets.
group_assignment = {}

for class_name, groups in class_groups.items():

    group_ids = list(groups.keys())
    random.shuffle(group_ids)

    total_images = sum(len(paths) for paths in groups.values())

    target_validation_images = round(
        total_images * VALIDATION_RATIO
    )

    validation_images = 0

    for leaf_id in group_ids:

        if leaf_id in group_assignment:
            continue

        group_size = len(groups[leaf_id])

        if validation_images < target_validation_images:

            group_assignment[leaf_id] = "validation"
            validation_images += group_size

        else:

            group_assignment[leaf_id] = "train"


# Build final image lists.
new_train = []
new_validation = []

for record in records:

    if group_assignment[record["leaf_id"]] == "validation":
        new_validation.append(record["path"])
    else:
        new_train.append(record["path"])


random.shuffle(new_train)
random.shuffle(new_validation)


# Final verification.
final_train_ids = {
    record["leaf_id"]
    for record in records
    if group_assignment[record["leaf_id"]] == "train"
}

final_validation_ids = {
    record["leaf_id"]
    for record in records
    if group_assignment[record["leaf_id"]] == "validation"
}

overlap = final_train_ids.intersection(final_validation_ids)

print("\nFinal verification:")
print("Training images:", len(new_train))
print("Validation images:", len(new_validation))
print("Training groups:", len(final_train_ids))
print("Validation groups:", len(final_validation_ids))
print("Train/validation overlap:", len(overlap))

if overlap:
    raise RuntimeError("Leaf-group leakage detected!")


# Save new files without touching the original files.
with open(
    PREPARED_DIR / "train_leaf_grouped_v2.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(new_train, f, indent=2)

with open(
    PREPARED_DIR / "validation_leaf_grouped_v2.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(new_validation, f, indent=2)

print("\nSUCCESS!")
print("New leaf-grouped datasets created.")
print("Original dataset files remain unchanged.")