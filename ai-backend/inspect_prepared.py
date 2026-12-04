import json
from pathlib import Path

files = [
    "dataset/PlantVillage/prepared/train.json",
    "dataset/PlantVillage/prepared/validation.json",
    "dataset/PlantVillage/prepared/test.json"
]

for file_path in files:
    path = Path(file_path)

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("\n" + "=" * 60)
    print("FILE:", path.name)
    print("TYPE:", type(data))
    print("RECORD COUNT:", len(data))

    if isinstance(data, list):
        print("FIRST RECORD:")
        print(data[0])

    elif isinstance(data, dict):
        print("KEYS:", list(data.keys()))

        for key, value in data.items():
            print(f"\n{key}:")

            if isinstance(value, list):
                print("Count:", len(value))
                if value:
                    print("First record:", value[0])
            else:
                print(value)

            if key not in ["data", "records", "samples"]:
                continue

            break