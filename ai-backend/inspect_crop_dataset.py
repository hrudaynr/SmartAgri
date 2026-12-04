import pandas as pd

DATASET_PATH = "dataset/CropRecommendation/Crop_recommendation.csv"

# Load dataset
df = pd.read_csv(DATASET_PATH)

print("\n========== DATASET OVERVIEW ==========")
print("Shape:", df.shape)

print("\n========== FIRST 5 RECORDS ==========")
print(df.head())

print("\n========== DATA TYPES ==========")
print(df.dtypes)

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum())

print("\n========== DUPLICATE RECORDS ==========")
print(df.duplicated().sum())

print("\n========== CROP CATEGORIES ==========")
print("Total crops:", df["label"].nunique())
print(df["label"].value_counts().sort_index())

print("\n========== STATISTICAL SUMMARY ==========")
print(df.describe())

print("\n========== DATASET INFORMATION ==========")
df.info()


