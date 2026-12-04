from pathlib import Path
from huggingface_hub import hf_hub_download

SPLIT_DIR = Path("dataset/PlantVillage/splits")
SPLIT_DIR.mkdir(parents=True, exist_ok=True)

FILES = [
    "color_train.txt",
    "color_test.txt"
]

for filename in FILES:

    print(f"\nDownloading {filename}...")

    path = hf_hub_download(
        repo_id="mohanty/PlantVillage",
        repo_type="dataset",
        filename=f"splits/{filename}",
        local_dir="dataset/PlantVillage"
    )

    print("Downloaded:", path)

print("\nOfficial splits downloaded successfully!")