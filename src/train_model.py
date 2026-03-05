import numpy as np
import pandas as pd
import pickle

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score


# Load dataset
data = pd.read_csv("dataset/heart_disease_data.csv")

# Split features and target
X = data.drop(columns="target")
Y = data["target"]

# Train Test Split
X_train, X_test, Y_train, Y_test = train_test_split(
    X, Y, test_size=0.2, stratify=Y, random_state=2
)

# Model
model = LogisticRegression(max_iter=1000)

# Train
model.fit(X_train, Y_train)

# Evaluate
train_pred = model.predict(X_train)
test_pred = model.predict(X_test)

print("Training Accuracy:", accuracy_score(Y_train, train_pred))
print("Testing Accuracy:", accuracy_score(Y_test, test_pred))

# Save model
with open("models/heart_model.pkl", "wb") as f:
    pickle.dump(model, f)

print("Model saved successfully!")