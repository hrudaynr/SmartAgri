import json
from pathlib import Path

BASE = Path("dataset/PlantVillage")

with open(BASE / "leaf_grouping" / "leaf-map.json", encoding="utf-8") as f:
    leaf_map = json.load(f)

print("=" * 65)
print("SEARCHING FOR CORN GRAY LEAF SPOT IDENTIFIERS")
print("=" * 65)

for key, value in leaf_map.items():
    if "glsp" in key.lower():
        print(key, ":", value)

print("\n" + "=" * 65)
print("CHECKING SPECIFIC IDENTIFIERS")
print("=" * 65)

test_ids = [
    "rs_glsp 9351",
    "rs_glsp 4472",
    "rs_glsp 9344",
    "rs_glsp 4383",
    "rs_glsp 4341"
]

for identifier in test_ids:
    print(identifier, "=>", leaf_map.get(identifier, "NOT FOUND"))

print("\n" + "=" * 65)
print("METADATA CLASS DISTRIBUTION")
print("=" * 65)

classes = {}

for values in leaf_map.values():
    for value in values:
        class_name = value.split(":::")[0]
        classes[class_name] = classes.get(class_name, 0) + 1

for class_name, count in sorted(classes.items()):
    print(f"{class_name}: {count}")