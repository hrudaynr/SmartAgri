from pathlib import Path
from huggingface_hub import hf_hub_download

OUTPUT_DIR = Path("dataset/PlantVillage/leaf_grouping")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Downloading leaf grouping metadata...")

path = hf_hub_download(
    repo_id="mohanty/PlantVillage",
    repo_type="dataset",
    filename="leaf_grouping/leaf-map.json",
    local_dir="dataset/PlantVillage"
)

print("\nDownload successful!")
print("Location:", path)
print("Size:", Path(path).stat().st_size, "bytes")