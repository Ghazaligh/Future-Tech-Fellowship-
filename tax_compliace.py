[11/26/2026 9:06 PM] Ghazali Muhammad Bashar: import os
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
)

# 1. Load or Generate Dataset
DATA_PATH = "zamfara_tax_data.csv"

if os.path.exists(DATA_PATH):
    df = pd.read_csv(DATA_PATH)
else:
    np.random.seed(42)
    n_samples = 2000
    lgas = [
        "Gusau",
        "Talata Mafara",
        "Kaura Namoda",
        "Bakura",
        "Bukkuyum",
        "Gummi",
        "Zurmi",
    ]
    sectors = [
        "Agriculture & Agro-Allied",
        "Retail & Commerce",
        "Transportation",
        "Hospitality & Services",
        "Small-Scale Manufacturing",
    ]

    df = pd.DataFrame({
        "Transaction_ID": [f"TXN-{i:05d}" for i in range(1, n_samples + 1)],
        "LGA": np.random.choice(
            lgas, size=n_samples, p=[0.35, 0.15, 0.12, 0.10, 0.10, 0.10, 0.08]
        ),
        "Economic_Sector": np.random.choice(
            sectors, size=n_samples, p=[0.30, 0.35, 0.15, 0.10, 0.10]
        ),
        "Assessed_Amount_NGN": np.random.randint(50000, 2500000, size=n_samples),
        "Historical_Delay_Count": np.random.poisson(lam=1.2, size=n_samples),
        "Business_Age_Years": np.random.randint(1, 25, size=n_samples),
    })

    prob = (
        0.10
        + (df["Historical_Delay_Count"] * 0.14)
        + (df["Assessed_Amount_NGN"] > 1500000).astype(int) * 0.22
    )
    prob = np.clip(prob, 0.05, 0.95)
    df["Non_Compliant"] = np.random.binomial(1, prob)
    df.to_csv(DATA_PATH, index=False)

print("Dataset Shape:", df.shape)
print("\nMissing Values:\n", df.isnull().sum())
print("\nOverall Non-Compliance Rate (%):", round(df["Non_Compliant"].mean() * 100, 2))

# 2. Exploratory Data Analysis (EDA)
lga_compliance = (
    df.groupby("LGA")
    .agg(
        Records=("Non_Compliant", "count"),
        Non_Compliant_Rate=("Non_Compliant", lambda s: round(s.mean() * 100, 2)),
    )
    .sort_values("Non_Compliant_Rate", ascending=False)
)
print("\nNon-Compliance by LGA:\n", lga_compliance)

sector_summary = (
    df.groupby("Economic_Sector")
    .agg(
        Total_Assessed_NGN=("Assessed_Amount_NGN", "sum"),
        Avg_Assessed_NGN=("Assessed_Amount_NGN", "mean"),
        Non_Compliant_Rate=("Non_Compliant", lambda s: round(s.mean() * 100, 2)),
    )
    .sort_values("Total_Assessed_NGN", ascending=False)
)
print("\nSector Summary:\n", sector_summary)

delay_compliance = (
    df.groupby("Historical_Delay_Count")
    .agg(
        Count=("Non_Compliant", "count"),
        Non_Compliant_Rate=("Non_Compliant", lambda s: round(s.mean() * 100, 2)),
    )
)
print("\nNon-Compliance by Historical Delay Count:\n", delay_compliance)

# 3. Preprocessing & Train/Test Split
feature_cols = [
    "LGA",
    "Economic_Sector",
    "Assessed_Amount_NGN",
    "Historical_Delay_Count",
    "Business_Age_Years",
]
target_col = "Non_Compliant"

X = df[feature_cols]
y = df[target_col]

numeric_features = [
    "Assessed_Amount_NGN",
    "Historical_Delay_Count",
    "Business_Age_Years",
]
categorical_features = ["LGA", "Economic_Sector"]

numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler()),
])

categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore")),
])

preprocessor = ColumnTransformer(transformers=[
    ("num", numeric_transformer, numeric_features),
    ("cat", categorical_transformer, categorical_features),
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)
[11/26/2026 9:06 PM] Ghazali Muhammad Bashar: # 4. Train & Evaluate Models
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
    "Random Forest": RandomForestClassifier(
        n_estimators=200, max_depth=10, random_state=42
    ),
}

for name, clf in models.items():
    pipe = Pipeline(steps=[
        ("preprocessor", preprocessor),
        ("classifier", clf),
    ])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)[:, 1]

    print(f"\n=== {name} ===")
    print(f"Accuracy : {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"Recall   : {recall_score(y_test, y_pred):.4f}")
    print(f"F1-Score : {f1_score(y_test, y_pred):.4f}")
    print(f"ROC-AUC  : {roc_auc_score(y_test, y_prob):.4f}")
    print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))