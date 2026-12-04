import requests

url = "https://huggingface.co/datasets/mohanty/PlantVillage/resolve/main/plant_village.py"

response = requests.get(url, timeout=30)
response.raise_for_status()

content = response.text

with open("official_plant_village.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Official loader downloaded successfully!")

for index, line in enumerate(content.splitlines(), start=1):
    if "image_identifier" in line or "leaf_id" in line or "lookup_key" in line:
        start = max(0, index - 5)
        end = min(len(content.splitlines()), index + 8)

        print(f"\nLines around {index}:")

        for number in range(start, end):
            print(f"{number + 1}: {content.splitlines()[number]}")