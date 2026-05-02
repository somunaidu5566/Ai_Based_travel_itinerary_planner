import pandas as pd
import numpy as np
import joblib
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

os.makedirs("models", exist_ok=True)

# ─────────────────────────────────────────
# 1. Intent Detection Model
#    Uses its OWN vectorizer (intent_vectorizer)
#    BUG FIX: original code shared one vectorizer for
#    both intent and POI — that broke both models.
# ─────────────────────────────────────────

intent_data = pd.DataFrame({
    "text": [
        "I want adventure trip",
        "I need peaceful vacation",
        "Looking for religious places",
        "Family tour planning",
        "Thrill and trekking trip",
        "Temple visit",
        "Beach relaxation",
        "historical monument sightseeing",
        "hill station cool climate",
        "I want to visit beaches",
        "pilgrimage yatra holy place",
        "want to explore forts palaces",
        "nature walk trekking hiking",
        "relaxing vacation calm quiet",
        "water sports adventure fun",
    ],
    "intent": [
        "adventure",
        "relaxation",
        "religious",
        "family",
        "adventure",
        "religious",
        "relaxation",
        "historical",
        "hill_station",
        "relaxation",
        "religious",
        "historical",
        "adventure",
        "relaxation",
        "adventure",
    ]
})

intent_vectorizer = TfidfVectorizer()
X_intent = intent_vectorizer.fit_transform(intent_data["text"])
y_intent = intent_data["intent"]

intent_model = LogisticRegression(max_iter=200)
intent_model.fit(X_intent, y_intent)

joblib.dump(intent_model,      "models/intent_model.pkl")
joblib.dump(intent_vectorizer, "models/intent_vectorizer.pkl")

print("✅ Intent model trained")

# ─────────────────────────────────────────
# 2. POI / TF-IDF Vectorizer
#    Separate vectorizer fitted on place descriptions.
#    BUG FIX: original used same vectorizer — POI vectors
#    were computed on intent vocab, giving garbage similarity.
# ─────────────────────────────────────────

import json
with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

places = data["places"]
descriptions = [p["description"] for p in places]

poi_vectorizer = TfidfVectorizer()
poi_vectors = poi_vectorizer.fit_transform(descriptions)

joblib.dump(poi_vectorizer, "models/poi_vectorizer.pkl")
joblib.dump(poi_vectors,    "models/poi_vectors.pkl")

print("✅ POI vectorizer trained")

# ─────────────────────────────────────────
# 3. Budget Predictor (Random Forest Regressor)
#    Expanded training data for better generalisation
# ─────────────────────────────────────────

budget_data = pd.DataFrame({
    "days":       [2,  3,  5,  4,  6,  3,  7,  1,  2,  4,  5,  8,  3,  6,  7],
    "people":     [2,  4,  3,  2,  5,  3,  6,  1,  2,  3,  4,  2,  5,  4,  6],
    "hotel_type": [1,  2,  3,  2,  3,  1,  3,  1,  2,  3,  2,  3,  1,  2,  3],
    "budget":  [10000,20000,35000,18000,50000,15000,60000,
                5000,12000,28000,32000,55000,22000,42000,65000]
})

X_budget = budget_data[["days", "people", "hotel_type"]]
y_budget = budget_data["budget"]

budget_model = RandomForestRegressor(n_estimators=100, random_state=42)
budget_model.fit(X_budget, y_budget)

joblib.dump(budget_model, "models/budget_model.pkl")
print("✅ Budget model trained")

# ─────────────────────────────────────────
# 4. Transport Predictor (Random Forest Classifier)
#    Expanded data for all 4 modes
# ─────────────────────────────────────────

transport_data = pd.DataFrame({
    "distance": [1,   5,   10,  2,   15,  3,   8,   0.5, 20,  12,  4,   7,   25,  1.5, 6],
    "budget":   [100, 200, 500, 150, 600, 120, 300, 80,  800, 400, 180, 250, 1000, 110, 220],
    "mode":     ["walk","auto","cab","walk","cab","auto","bus",
                 "walk","cab","bus","auto","bus","cab","walk","auto"]
})

X_transport = transport_data[["distance", "budget"]]
y_transport = transport_data["mode"]

transport_model = RandomForestClassifier(n_estimators=100, random_state=42)
transport_model.fit(X_transport, y_transport)

joblib.dump(transport_model, "models/transport_model.pkl")
print("✅ Transport model trained")

print("\n🎉 All models trained and saved to models/")
