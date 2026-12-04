import os
import json
import joblib
import pandas as pd

from sklearn.model_selection import (
    train_test_split,
    StratifiedKFold,
    cross_validate
)

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
    GradientBoostingClassifier
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)


# ==========================================
# 1. LOAD DATASET
# ==========================================

DATASET_PATH = "dataset/CropRecommendation/Crop_recommendation.csv"

df = pd.read_csv(DATASET_PATH)

X = df.drop("label", axis=1)
y = df["label"]

print("\nDataset loaded successfully")
print("Dataset shape:", df.shape)
print("Number of crops:", y.nunique())


# ==========================================
# 2. TRAIN-TEST SPLIT
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))


# ==========================================
# 3. DEFINE MODELS
# ==========================================

models = {

    "Logistic Regression": Pipeline([
        ("scaler", StandardScaler()),
        ("model", LogisticRegression(max_iter=3000))
    ]),

    "KNN": Pipeline([
        ("scaler", StandardScaler()),
        ("model", KNeighborsClassifier(n_neighbors=5))
    ]),

    "SVM": Pipeline([
        ("scaler", StandardScaler()),
        ("model", SVC(kernel="rbf"))
    ]),

    "Decision Tree": DecisionTreeClassifier(
        random_state=42
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1
    ),

    "Extra Trees": ExtraTreesClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        random_state=42
    )
}


# ==========================================
# 4. CROSS VALIDATION
# ==========================================

cv = StratifiedKFold(
    n_splits=5,
    shuffle=True,
    random_state=42
)

scoring = {
    "accuracy": "accuracy",
    "precision": "precision_macro",
    "recall": "recall_macro",
    "f1": "f1_macro"
}

results = []

print("\n========== MODEL COMPARISON ==========")

for name, model in models.items():

    scores = cross_validate(
        model,
        X_train,
        y_train,
        cv=cv,
        scoring=scoring,
        n_jobs=-1
    )

    result = {
        "Model": name,
        "Accuracy": scores["test_accuracy"].mean(),
        "Precision": scores["test_precision"].mean(),
        "Recall": scores["test_recall"].mean(),
        "F1": scores["test_f1"].mean()
    }

    results.append(result)

    print(f"\n{name}")
    print(f"Accuracy:  {result['Accuracy']:.4f}")
    print(f"Precision: {result['Precision']:.4f}")
    print(f"Recall:    {result['Recall']:.4f}")
    print(f"F1 Score:  {result['F1']:.4f}")


# ==========================================
# 5. SELECT BEST MODEL
# ==========================================

results_df = pd.DataFrame(results)

results_df = results_df.sort_values(
    by="F1",
    ascending=False
)

print("\n========== FINAL MODEL RANKING ==========")
print(results_df.to_string(index=False))

best_model_name = results_df.iloc[0]["Model"]

best_model = models[best_model_name]

print("\nSelected Model:", best_model_name)


# ==========================================
# 6. TRAIN SELECTED MODEL
# ==========================================

best_model.fit(X_train, y_train)

y_pred = best_model.predict(X_test)


# ==========================================
# 7. TEST EVALUATION
# ==========================================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test,
    y_pred,
    average="macro"
)

recall = recall_score(
    y_test,
    y_pred,
    average="macro"
)

f1 = f1_score(
    y_test,
    y_pred,
    average="macro"
)

print("\n========== TEST SET RESULTS ==========")

print(f"Accuracy:  {accuracy * 100:.2f}%")
print(f"Precision: {precision * 100:.2f}%")
print(f"Recall:    {recall * 100:.2f}%")
print(f"F1 Score:  {f1 * 100:.2f}%")


# ==========================================
# 8. CLASSIFICATION REPORT
# ==========================================

print("\n========== CLASSIFICATION REPORT ==========")

print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)


# ==========================================
# 9. SAVE MODEL AND RESULTS
# ==========================================

os.makedirs("models/crop_recommendation", exist_ok=True)

MODEL_PATH = "models/crop_recommendation/best_crop_model.pkl"

joblib.dump(best_model, MODEL_PATH)

results_data = {
    "selected_model": best_model_name,
    "test_accuracy": accuracy,
    "test_precision_macro": precision,
    "test_recall_macro": recall,
    "test_f1_macro": f1,
    "training_records": len(X_train),
    "testing_records": len(X_test),
    "features": list(X.columns),
    "classes": sorted(y.unique().tolist())
}

with open(
    "models/crop_recommendation/evaluation_results.json",
    "w"
) as file:

    json.dump(results_data, file, indent=4)

results_df.to_csv(
    "models/crop_recommendation/model_comparison.csv",
    index=False
)

print("\nModel saved successfully!")
print("Model location:", MODEL_PATH)

print("\nCrop recommendation training completed!")