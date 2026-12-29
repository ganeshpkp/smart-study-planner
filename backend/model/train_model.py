
import pandas as pd
import joblib
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# 1. Set file path
BASE_DIR = Path(__file__).resolve().parent

# 2. Load dataset
data = pd.read_csv(BASE_DIR.parent / "data" / "student_data.csv")

# 3. Separate input and output
X = data.drop("risk_level", axis=1)
y = data["risk_level"]

# 4. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# 5. Create model
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

# 6. Train model
model.fit(X_train, y_train)

# 7. Make predictions
predictions = model.predict(X_test)

# 8. Evaluate model
accuracy = accuracy_score(y_test, predictions)

print("Model Accuracy:", accuracy)
print("\nClassification Report:")
print(classification_report(y_test, predictions, zero_division=0))

# 9. Save model
joblib.dump(model, BASE_DIR / "study_risk_model.pkl")

print("\nModel saved successfully!")
