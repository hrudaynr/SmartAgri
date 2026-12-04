import random
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent

IMAGE_DIR = (
    BASE_DIR
    / "dataset"
    / "PlantVillage"
    / "extracted"
    / "raw"
    / "color"
)

CLASSES = [
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Northern_Leaf_Blight"
]

random.seed(42)

fig, axes = plt.subplots(2, 5, figsize=(16, 7))

for row, class_name in enumerate(CLASSES):

    folder = IMAGE_DIR / class_name

    images = list(folder.glob("*.JPG"))

    selected = random.sample(
        images,
        min(5, len(images))
    )

    for col, image_path in enumerate(selected):

        image = Image.open(image_path).convert("RGB")

        axes[row, col].imshow(image)

        axes[row, col].set_title(
            class_name.split("___")[1],
            fontsize=9
        )

        axes[row, col].axis("off")

plt.tight_layout()

plt.savefig(
    "corn_disease_comparison.png",
    dpi=200
)

plt.show()