from pathlib import Path

SPLIT_DIR = Path("dataset/PlantVillage/splits")

for filename in ["color_train.txt", "color_test.txt"]:

    path = SPLIT_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    print(f"\n{filename}")
    print("-" * 50)
    print("Total entries:", len(lines))

    print("\nFirst 5 entries:")
    for line in lines[:5]:
        print(line.strip())