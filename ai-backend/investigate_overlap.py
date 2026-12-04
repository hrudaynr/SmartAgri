import json
from pathlib import Path
from collections import defaultdict

BASE = Path("dataset/PlantVillage")
PREPARED = BASE / "prepared"

with open(PREPARED / "train.json", encoding="utf-8") as f:
    train_paths = json.load(f)

with open(PREPARED / "validation.json", encoding="utf-8") as f:
    validation_paths = json.load(f)

with open(PREPARED / "test.json", encoding="utf-8") as f:
    test_paths = json.load(f)

with open(BASE / "leaf_grouping" / "leaf-map.json", encoding="utf-8") as f:
    leaf_map = json.load(f)


def get_leaf_id(image_path):
    path = Path(image_path)

    image_identifier = path.name.replace("_final_masked", "")

    if "___" in image_identifier:
        image_identifier = image_identifier.split("___")[-1]

    image_identifier = image_identifier.split("copy")[0]

    for ext in [".jpg", ".JPG", ".png", ".PNG"]:
        image_identifier = image_identifier.replace(ext, "")

    image_identifier = image_identifier.strip()
    lookup_key = image_identifier.lower()

    if lookup_key in leaf_map:
        suggestions = leaf_map[lookup_key]

        if len(suggestions) == 1:
            return suggestions[0]

        for suggestion in suggestions:
            if path.parent.name in suggestion:
                return suggestion

    return f"fallback_{image_identifier}"


train_lookup = defaultdict(list)
test_lookup = defaultdict(list)

for path in train_paths + validation_paths:
    train_lookup[get_leaf_id(path)].append(path)

for path in test_paths:
    test_lookup[get_leaf_id(path)].append(path)

overlaps = set(train_lookup) & set(test_lookup)

print("Total overlapping identifiers:", len(overlaps))

mapped = [x for x in overlaps if not x.startswith("fallback_")]
fallback = [x for x in overlaps if x.startswith("fallback_")]

print("Metadata-based overlaps:", len(mapped))
print("Fallback-based overlaps:", len(fallback))

print("\nFIRST 20 FALLBACK OVERLAPS")

for identifier in fallback[:20]:

    print("\nIdentifier:", identifier)

    print("TRAINING:")
    for path in train_lookup[identifier][:3]:
        print(" ", path)

    print("TEST:")
    for path in test_lookup[identifier][:3]:
        print(" ", path)