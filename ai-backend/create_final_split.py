import json
import random
from pathlib import Path
from collections import defaultdict, Counter

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DATASET_DIR = BASE_DIR / "dataset" / "PlantVillage"
PREPARED_DIR = DATASET_DIR / "prepared"

TRAIN_FILE = PREPARED_DIR / "train.json"
VALIDATION_FILE = PREPARED_DIR / "validation.json"
TEST_FILE = PREPARED_DIR / "test.json"

LEAF_MAP_FILE = DATASET_DIR / "leaf_grouping" / "leaf-map.json"

OUTPUT_TRAIN = PREPARED_DIR / "train_final.json"
OUTPUT_VAL = PREPARED_DIR / "validation_final.json"
OUTPUT_TEST = PREPARED_DIR / "test_final.json"
OUTPUT_EXCLUDED = PREPARED_DIR / "excluded_overlap.json"
OUTPUT_REPORT = PREPARED_DIR / "final_split_report.json"

VALIDATION_RATIO = 0.15
RANDOM_SEED = 42

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


train_paths = load_json(TRAIN_FILE)
validation_paths = load_json(VALIDATION_FILE)
test_paths = load_json(TEST_FILE)
leaf_map = load_json(LEAF_MAP_FILE)

# Original training pool includes old train + validation.
training_pool = train_paths + validation_paths

print("=" * 60)
print("CREATING FINAL LEAF-GROUP-AWARE DATASET")
print("=" * 60)

print(f"Original training pool: {len(training_pool)}")
print(f"Official test images:   {len(test_paths)}")

# --------------------------------------------------
# OFFICIAL LEAF IDENTIFIER EXTRACTION
# --------------------------------------------------

def get_leaf_id(image_path):
    file_name = Path(image_path).name

    image_identifier = file_name.replace("_final_masked", "")

    if "___" in image_identifier:
        image_identifier = image_identifier.split("___")[-1]

    image_identifier = image_identifier.split("copy")[0]

    for extension in [".jpg", ".JPG", ".png", ".PNG"]:
        image_identifier = image_identifier.replace(extension, "")

    image_identifier = image_identifier.strip()

    lookup_key = image_identifier.lower().strip()

    class_name = Path(image_path).parent.name

    leaf_id = "unknown"

    if lookup_key in leaf_map:
        suggestions = leaf_map[lookup_key]

        if len(suggestions) == 1:
            leaf_id = suggestions[0]

        else:
            found = False

            for suggestion in suggestions:
                if class_name in suggestion:
                    leaf_id = suggestion
                    found = True
                    break

            if not found:
                leaf_id = f"fallback_{image_identifier}"

    else:
        leaf_id = f"fallback_{image_identifier}"

    return leaf_id


# --------------------------------------------------
# REMOVE TRAINING IMAGES THAT OVERLAP WITH TEST
# --------------------------------------------------

test_groups = {
    get_leaf_id(path)
    for path in test_paths
}

excluded_paths = []
remaining_paths = []

for path in training_pool:

    leaf_id = get_leaf_id(path)

    if leaf_id in test_groups:
        excluded_paths.append(path)
    else:
        remaining_paths.append(path)


print("\nOVERLAP REMOVAL")
print("-" * 60)

print(f"Excluded training images: {len(excluded_paths)}")
print(f"Remaining training pool:  {len(remaining_paths)}")

# --------------------------------------------------
# GROUP REMAINING IMAGES BY LEAF ID
# --------------------------------------------------

groups_by_class = defaultdict(lambda: defaultdict(list))

for path in remaining_paths:

    class_name = Path(path).parent.name
    leaf_id = get_leaf_id(path)

    groups_by_class[class_name][leaf_id].append(path)


# A leaf group must not belong to multiple classes.
group_classes = defaultdict(set)

for class_name, groups in groups_by_class.items():
    for leaf_id in groups:
        group_classes[leaf_id].add(class_name)

mixed_groups = {
    leaf_id: classes
    for leaf_id, classes in group_classes.items()
    if len(classes) > 1
}

if mixed_groups:
    raise RuntimeError(
        f"Found {len(mixed_groups)} leaf groups across multiple classes. "
        "Inspect these groups before splitting."
    )

# --------------------------------------------------
# GROUP-AWARE TRAIN / VALIDATION SPLIT
# --------------------------------------------------

random.seed(RANDOM_SEED)

final_train = []
final_validation = []

for class_name, groups in groups_by_class.items():

    group_ids = list(groups.keys())
    random.shuffle(group_ids)

    total_images = sum(
        len(images) for images in groups.values()
    )

    target_validation = round(
        total_images * VALIDATION_RATIO
    )

    validation_count = 0

    validation_groups = set()

    # Keep complete leaf groups together.
    for leaf_id in group_ids:

        if validation_count >= target_validation:
            break

        validation_groups.add(leaf_id)
        validation_count += len(groups[leaf_id])

    # Ensure both partitions have images when possible.
    if len(group_ids) > 1 and len(validation_groups) == len(group_ids):
        validation_groups.remove(group_ids[-1])

    for leaf_id, images in groups.items():

        if leaf_id in validation_groups:
            final_validation.extend(images)
        else:
            final_train.extend(images)


# --------------------------------------------------
# VERIFICATION
# --------------------------------------------------

def get_group_set(paths):
    return {get_leaf_id(path) for path in paths}


train_groups = get_group_set(final_train)
validation_groups = get_group_set(final_validation)
test_groups = get_group_set(test_paths)

train_val_overlap = train_groups & validation_groups
train_test_overlap = train_groups & test_groups
val_test_overlap = validation_groups & test_groups

print("\nFINAL VERIFICATION")
print("-" * 60)

print(f"Train/Validation overlap: {len(train_val_overlap)}")
print(f"Train/Test overlap:       {len(train_test_overlap)}")
print(f"Validation/Test overlap:  {len(val_test_overlap)}")

if train_val_overlap or train_test_overlap or val_test_overlap:
    raise RuntimeError("Leaf-group overlap detected. Final split rejected.")

# --------------------------------------------------
# CHECK CLASS DISTRIBUTION
# --------------------------------------------------

def class_counts(paths):
    return dict(sorted(Counter(
        Path(path).parent.name for path in paths
    ).items()))


train_classes = class_counts(final_train)
validation_classes = class_counts(final_validation)
test_classes = class_counts(test_paths)

all_classes = set(train_classes) | set(validation_classes) | set(test_classes)

print("\nCLASS DISTRIBUTION")
print("-" * 60)

for class_name in sorted(all_classes):

    print(
        f"{class_name}: "
        f"Train={train_classes.get(class_name, 0)}, "
        f"Validation={validation_classes.get(class_name, 0)}, "
        f"Test={test_classes.get(class_name, 0)}"
    )


# --------------------------------------------------
# SAVE FINAL DATASETS
# --------------------------------------------------

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


save_json(OUTPUT_TRAIN, final_train)
save_json(OUTPUT_VAL, final_validation)
save_json(OUTPUT_TEST, test_paths)
save_json(OUTPUT_EXCLUDED, excluded_paths)

report = {
    "original_training_pool": len(training_pool),
    "excluded_overlap_images": len(excluded_paths),
    "final_training_images": len(final_train),
    "final_validation_images": len(final_validation),
    "official_test_images": len(test_paths),
    "number_of_classes": len(all_classes),
    "train_validation_overlap": len(train_val_overlap),
    "train_test_overlap": len(train_test_overlap),
    "validation_test_overlap": len(val_test_overlap),
    "random_seed": RANDOM_SEED,
    "validation_ratio": VALIDATION_RATIO,
    "train_class_counts": train_classes,
    "validation_class_counts": validation_classes,
    "test_class_counts": test_classes
}

save_json(OUTPUT_REPORT, report)

# --------------------------------------------------
# FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 60)
print("FINAL DATASET CREATED SUCCESSFULLY")
print("=" * 60)

print(f"Training:   {len(final_train)}")
print(f"Validation: {len(final_validation)}")
print(f"Testing:    {len(test_paths)}")
print(f"Excluded:   {len(excluded_paths)}")

print("\nFiles saved inside:")
print(PREPARED_DIR)

print("\nAll three leaf-group overlap checks passed.")