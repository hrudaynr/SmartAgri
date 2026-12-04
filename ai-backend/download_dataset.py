from huggingface_hub import hf_hub_download
from pathlib import Path
import zipfile

BASE_DIR = Path("dataset/PlantVillage")

BASE_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 50)
print("       SMART AGRI - PLANTVILLAGE DATASET")
print("=" * 50)

# Download actual dataset archive
print("\n[1/3] Downloading PlantVillage data.zip...")

zip_path = hf_hub_download(
    repo_id="mohanty/PlantVillage",
    repo_type="dataset",
    filename="data.zip",
    local_dir=str(BASE_DIR)
)

print("Download successful!")
print("Archive:", zip_path)

# Extract dataset
print("\n[2/3] Extracting images...")

EXTRACT_DIR = BASE_DIR / "extracted"
EXTRACT_DIR.mkdir(parents=True, exist_ok=True)

with zipfile.ZipFile(zip_path, "r") as zip_ref:
    zip_ref.extractall(EXTRACT_DIR)

print("Extraction completed!")

# Count images
print("\n[3/3] Checking dataset...")

extensions = {".jpg", ".jpeg", ".png"}

image_files = [
    file for file in EXTRACT_DIR.rglob("*")
    if file.is_file() and file.suffix.lower() in extensions
]

class_folders = [
    folder for folder in EXTRACT_DIR.rglob("*")
    if folder.is_dir() and any(
        child.is_file() and child.suffix.lower() in extensions
        for child in folder.iterdir()
    )
]

print("\nDataset Summary")
print("-" * 40)
print("Total images:", len(image_files))
print("Image folders:", len(class_folders))

print("\nDataset downloaded successfully!")

print("Location:", EXTRACT_DIR.resolve())