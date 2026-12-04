import json
from pathlib import Path

path = Path("dataset/PlantVillage/leaf_grouping/leaf-map.json")

with open(path, "r", encoding="utf-8") as file:
    data = json.load(file)

print("Total records:", len(data))

print("\nFirst 20 records:")

for index, (key, value) in enumerate(data.items()):
    print(f"\nKey: {key}")
    print("Value:", value)

    if index == 19:
        break

print("\nChecking value types:")

for key, value in list(data.items())[:10]:
    print(key, "->", type(value), value)