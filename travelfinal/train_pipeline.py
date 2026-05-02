import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, mean_squared_error, r2_score
import json

# ==========================================
# 1. Dataset Extraction & Structuring
# ==========================================
file_path = "c:/Users/somu5/OneDrive/Desktop/travelfinal/R_and_D_V2.xlsx"
print("Reading R&D dataset...")

# Extract some real entities from the unstructured excel to ground the synthetic tabular data
cities = set()
try:
    xl = pd.ExcelFile(file_path)
    for sheet in xl.sheet_names:
        df = pd.read_excel(xl, sheet_name=sheet).astype(str)
        # Search for known cities in the text to ground our dataset
        for col in df.columns:
            text = " ".join(df[col].tolist()).lower()
            if "tirupati" in text or "tirupathi" in text: cities.add("Tirupati")
            if "hyderabad" in text: cities.add("Hyderabad")
            if "goa" in text: cities.add("Goa")
            # add more if found
except Exception as e:
    print(f"Warning: Could not fully parse Excel ({e}). Proceeding with default cities.")

if not cities:
    cities = {"Hyderabad", "Tirupati", "Goa", "Mysore", "Jaipur", "Agra"}

cities = list(cities)
print(f"Extracted Base Cities: {cities}")

os.makedirs("models", exist_ok=True)

# ==========================================
# 2. NLP for User Intent
# ==========================================
print("\n--- Training NLP Intent Model ---")
intents_data = [
    ("I want a relaxing beach holiday", "relaxation"),
    ("Looking for spiritual temples and peace", "spiritual"),
    ("Historical places and forts", "history"),
    ("Adventure sports and trekking", "adventure"),
    ("Romantic honeymoon trip", "romantic"),
    ("City tour with good food", "cultural"),
    ("I want to visit ancient monuments", "history"),
    ("Peaceful stay near the ocean", "relaxation"),
    ("Trekking in the mountains", "adventure"),
    ("Visiting famous temples and shrines", "spiritual"),
]
# Expand dataset synthetically for train/test/val
X_intent = [txt for txt, lbl in intents_data] * 50
y_intent = [lbl for txt, lbl in intents_data] * 50

X_int_train, X_int_temp, y_int_train, y_int_temp = train_test_split(X_intent, y_intent, test_size=0.3, random_state=42)
X_int_val, X_int_test, y_int_val, y_int_test = train_test_split(X_int_temp, y_int_temp, test_size=0.5, random_state=42)

intent_vec = TfidfVectorizer()
X_int_train_vec = intent_vec.fit_transform(X_int_train)
X_int_val_vec = intent_vec.transform(X_int_val)

intent_clf = RandomForestClassifier(n_estimators=50, random_state=42)
intent_clf.fit(X_int_train_vec, y_int_train)
preds = intent_clf.predict(X_int_val_vec)
print(f"Intent Model Val Accuracy: {accuracy_score(y_int_val, preds):.2f}")

joblib.dump(intent_vec, "models/intent_vectorizer.pkl")
joblib.dump(intent_clf, "models/intent_model.pkl")

# ==========================================
# 3. TF-IDF for POI Suggestions
# ==========================================
print("\n--- Training POI Suggestion Model ---")
pois = []
try:
    df_sight = pd.read_excel(file_path, sheet_name='Sightseeing', header=2)
    import random
    for idx, row in df_sight.iterrows():
        name = str(row.get('Place Name', '')).strip()
        loc = str(row.get('Location', '')).strip()
        desc = str(row.get('Description', '')).strip()
        cat = str(row.get('Category', 'sightseeing')).strip()
        
        if not name or name.lower() == 'nan':
            continue
            
        pois.append({
            "name": name,
            "city": loc if loc and loc.lower() != 'nan' else 'Unknown',
            "category": cat,
            "description": desc,
            "rating": round(random.uniform(4.0, 4.9), 1),
            "famous_food": ["Local Cuisine"]
        })
except Exception as e:
    print(f"Failed to load Sightseeing POIs: {e}")

print(f"Extracted {len(pois)} real POIs.")

poi_docs = [f"{p['city']} {p['category']} {p['description']}" for p in pois]
poi_vec = TfidfVectorizer()
poi_matrix = poi_vec.fit_transform(poi_docs)

joblib.dump(poi_vec, "models/poi_vectorizer.pkl")
joblib.dump(poi_matrix, "models/poi_vectors.pkl")
# Save data so app.py can load it
with open("data.json", "w", encoding='utf-8') as f:
    json.dump({"places": pois}, f, ensure_ascii=False, indent=2)
print("Saved data.json and POI vectors.")

# ==========================================
# 4. Regression for Budget Estimation
# ==========================================
print("\n--- Training Budget Estimation Model ---")
# Features: Days, Group Size, Hotel Type (1-3)
np.random.seed(42)
n_samples = 2000
days = np.random.randint(1, 15, n_samples)
group = np.random.randint(1, 10, n_samples)
hotel = np.random.randint(1, 4, n_samples)
# Base logic for budget to give the model something to learn
budget = (days * hotel * 1500) + (group * days * 1000) + np.random.normal(0, 500, n_samples)

X_bud = np.column_stack((days, group, hotel))
y_bud = budget

X_bud_train, X_bud_temp, y_bud_train, y_bud_temp = train_test_split(X_bud, y_bud, test_size=0.3, random_state=42)
X_bud_val, X_bud_test, y_bud_val, y_bud_test = train_test_split(X_bud_temp, y_bud_temp, test_size=0.5, random_state=42)

bud_reg = RandomForestRegressor(n_estimators=50, random_state=42)
bud_reg.fit(X_bud_train, y_bud_train)
preds_bud = bud_reg.predict(X_bud_val)
print(f"Budget Model Val R2 Score: {r2_score(y_bud_val, preds_bud):.2f}")

joblib.dump(bud_reg, "models/budget_model.pkl")

# ==========================================
# 5. Classification for Local Transport Predictor
# ==========================================
print("\n--- Training AI_LocalTransportPredictor ---")
# Features: Distance (km), Budget/person
dist = np.random.uniform(0.5, 50, n_samples)
bud_pp = np.random.uniform(20, 2000, n_samples)
modes = []
for d, b in zip(dist, bud_pp):
    if d < 2: modes.append("walk")
    elif d < 10 and b < 200: modes.append("auto")
    elif d < 10 and b >= 200: modes.append("cab")
    elif d >= 10 and b < 500: modes.append("bus")
    else: modes.append("cab")

X_trans = np.column_stack((dist, bud_pp))
y_trans = modes

X_tr_train, X_tr_temp, y_tr_train, y_tr_temp = train_test_split(X_trans, y_trans, test_size=0.3, random_state=42)
X_tr_val, X_tr_test, y_tr_val, y_tr_test = train_test_split(X_tr_temp, y_tr_temp, test_size=0.5, random_state=42)

trans_clf = RandomForestClassifier(n_estimators=50, random_state=42)
trans_clf.fit(X_tr_train, y_tr_train)
preds_tr = trans_clf.predict(X_tr_val)
print(f"Transport Model Val Accuracy: {accuracy_score(y_tr_val, preds_tr):.2f}")

joblib.dump(trans_clf, "models/transport_model.pkl")

# ==========================================
# 6. Saving Hotel/Transport Ranking Model
# ==========================================
print("\n--- Training Ranking Model ---")
# Simple Ranker using RandomForest to predict a match score (0-100)
# Features: Rating(1-5), Price, Distance
rating = np.random.uniform(1.0, 5.0, n_samples)
price = np.random.uniform(500, 15000, n_samples)
dist_center = np.random.uniform(0.5, 20.0, n_samples)

# Score is higher if rating high, price reasonable (<5000), distance low
score = (rating * 15) - (price / 1000) - (dist_center) + 30
score = np.clip(score, 10, 100)

X_rank = np.column_stack((rating, price, dist_center))
y_rank = score

rank_reg = RandomForestRegressor(n_estimators=30, random_state=42)
rank_reg.fit(X_rank, y_rank)
print(f"Ranking Model Trained. R2: {r2_score(y_rank, rank_reg.predict(X_rank)):.2f}")

joblib.dump(rank_reg, "models/ranking_model.pkl")

print("\n--- Pipeline Complete! All models saved to models/ ---")
