from pathlib import Path

DATASET_DIR = Path("dataset/PlantVillage/extracted/raw")

print("\nPLANTVILLAGE DATASET STRUCTURE")
print("=" * 65)

for folder in sorted(DATASET_DIR.iterdir()):

    if folder.is_dir():

        images = [
            file for file in folder.rglob("*")
            if file.suffix.lower() in {".jpg", ".jpeg", ".png"}
        ]

        subfolders = [
            item.name for item in folder.iterdir()
            if item.is_dir()
        ]

        print(f"\nFolder: {folder.name}")
        print(f"Images: {len(images)}")
        print(f"Subfolders: {subfolders}")

print("\nInspection completed!")