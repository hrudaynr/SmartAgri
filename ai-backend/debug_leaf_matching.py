import json
from pathlib import Path

BASE = Path("dataset/PlantVillage")

with open(BASE / "prepared/train.json", encoding="utf-8") as f:
    train = json.load(f)

with open(BASE / "prepared/validation.json", encoding="utf-8") as f:
    validation = json.load(f)

with open(BASE / "leaf_grouping/leaf-map.json", encoding="utf-8") as f:
    leaf_map = json.load(f)

print("=" * 60)
print("SAMPLE IMAGE FILENAMES")
print("=" * 60)

for path in (train + validation)[:15]:
    print(Path(path).name)

print("\n" + "=" * 60)
print("SAMPLE LEAF MAP KEYS")
print("=" * 60)

for key in list(leaf_map.keys())[:15]:
    print(key)

print("\n" + "=" * 60)
print("UNMATCHED IMAGE EXAMPLES")
print("=" * 60)

count = 0

for image_path in train + validation:

    path = Path(image_path)
    class_name = path.parent.name

    image_identifier = path.stem

    if "___" in image_identifier:
        image_identifier = image_identifier.split("___")[-1]

    image_identifier = image_identifier.lower().strip()

    suggestions = leaf_map.get(image_identifier, [])

    matching = any(
        item.split(":::")[0] == class_name
        for item in suggestions
    )

    if not matching:
        print("\nImage:", path.name)
        print("Class:", class_name)
        print("Extracted identifier:", image_identifier)
        print("Possible metadata:", suggestions)

        count += 1

        if count == 20:
            break

print("\nDisplayed unmatched examples:", count)
print("Total metadata keys:", len(leaf_map))