
import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# Step 1: Load dataset
data = pd.read_csv("dataset/rainfall.csv")

print("Dataset Loaded Successfully!")
print(data.head())

# Step 2: Select input and output
X = data[["Rainfall", "Humidity", "Temperature"]]
y = data["Intensity"]

# Step 3: Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42
)

# Step 4: Create model
model = RandomForestClassifier(random_state=42)

# Step 5: Train model
model.fit(X_train, y_train)

# Step 6: Test model
predictions = model.predict(X_test)

print("\nModel Accuracy:", accuracy_score(y_test, predictions))
print("\nClassification Report:")
print(classification_report(y_test, predictions, zero_division=0))

# Step 7: Save model
with open("rainfall_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("\nModel Saved Successfully!")

