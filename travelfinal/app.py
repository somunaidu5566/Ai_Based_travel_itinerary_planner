"""
Jatayu AI Travel Planner — FastAPI Backend
Run: uvicorn app:app --reload --host 0.0.0.0 --port 8000

BUGS FIXED from original:
  1. Duplicate @app.get("/") route removed
  2. Shared vectorizer split into intent_vectorizer + poi_vectorizer
     (original re-fitted the vectorizer on POI data, destroying intent model)
  3. recommend_places: poi_data (undefined) → uses `places` list properly
  4. Added CORS middleware so the HTML frontend can call this API
  5. Imports moved to top, json import was in the middle
  6. recommend_places now returns full place objects (name, city, rating, food)
  7. Added /plan endpoint that calls all 4 models and returns complete itinerary
"""

import json
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
import mysql.connector
import bcrypt
import jwt
from datetime import datetime, timedelta
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import joblib
import numpy as np
import os
from sklearn.metrics.pairwise import cosine_similarity

# ── App Setup ──────────────────────────────────────────────────────────────────
app = FastAPI(title="Jatayu AI Travel Planner")

# CORS — keep this for any external clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Load Data ──────────────────────────────────────────────────────────────────
with open("data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

places = data["places"]
descriptions = [p["description"] for p in places]

try:
    with open("hotels.json", "r", encoding="utf-8") as f:
        all_hotels = json.load(f)
except Exception:
    all_hotels = []

try:
    with open("food.json", "r", encoding="utf-8") as f:
        all_food = json.load(f)
except Exception:
    all_food = []

try:
    with open("transport.json", "r", encoding="utf-8") as f:
        all_transport = json.load(f)
except Exception:
    all_transport = []

# ── Load Models ────────────────────────────────────────────────────────────────
# BUG FIX: two separate vectorizers — one for intent, one for POI similarity
intent_vectorizer = joblib.load("models/intent_vectorizer.pkl")
poi_vectorizer    = joblib.load("models/poi_vectorizer.pkl")
poi_vectors       = joblib.load("models/poi_vectors.pkl")

intent_model    = joblib.load("models/intent_model.pkl")
budget_model    = joblib.load("models/budget_model.pkl")
transport_model = joblib.load("models/transport_model.pkl")
ranking_model   = joblib.load("models/ranking_model.pkl")

# Transport mode → icon + label lookup
TRANSPORT_META = {
    "walk": {"icon": "🚶", "label": "Walking",      "detail": "Short hops under 2 km"},
    "auto": {"icon": "🛺", "label": "Auto Rickshaw", "detail": "Local city hops 2–8 km"},
    "bus":  {"icon": "🚌", "label": "Bus",           "detail": "Budget intercity/local option"},
    "cab":  {"icon": "🚗", "label": "Cab (Ola/Uber)","detail": "Comfortable door-to-door travel"},
}

# Hotel type label
HOTEL_LABELS = {1: "Budget", 2: "Mid-range", 3: "Luxury"}

# Approximate distances (km from Hyderabad) for demo transport logic
CITY_DISTANCES = {
    "Hyderabad": 5, "Tirupati": 560, "Goa": 640, "Mysore": 740,
    "Jaipur": 1500, "Agra": 1500, "Alleppey": 1300, "Ooty": 800,
    "Manali": 2200, "Varanasi": 1500, "Darjeeling": 1800,
    "Amritsar": 1900, "Shimla": 1800, "Udaipur": 1200,
    "Port Blair": 2000, "Hampi": 380,
}


# ── Endpoints ──────────────────────────────────────────────────────────────────

@app.get("/")
def home():
    """Serve the frontend — open http://localhost:8000 in your browser"""
    return FileResponse("index.html")

@app.get("/health")
def health():
    return {"message": "Jatayu AI Travel Planner Running Successfully 🚀"}


@app.get("/destinations")
def get_destinations():
    """Return the list of extracted destinations from R&D data."""
    try:
        with open("extracted_places.json", "r", encoding="utf-8") as f:
            places = json.load(f)
        return {"destinations": places}
    except Exception:
        # Fallback if file is missing
        return {"destinations": ["Hyderabad", "Tirupati"]}


@app.get("/predict_intent")
def predict_intent(text: str):
    """Classify travel intent from free text."""
    vec = intent_vectorizer.transform([text])
    prediction = intent_model.predict(vec)
    proba = intent_model.predict_proba(vec).max()
    return {
        "intent": prediction[0],
        "confidence": round(float(proba) * 100, 1)
    }


@app.get("/recommend_places")
def recommend_places(query: str, top: int = 5):
    """
    TF-IDF cosine similarity — returns top N matching places.
    BUG FIX: Boosts score if city or name is directly mentioned in the query.
    """
    query_vec = poi_vectorizer.transform([query])
    similarity = cosine_similarity(query_vec, poi_vectors)[0]
    
    query_lower = query.lower()
    for i, p in enumerate(places):
        city = p.get("city", "").lower()
        name = p.get("name", "").lower()
        if (city and city in query_lower) or (name and name in query_lower):
            similarity[i] += 1.0  # Big boost for direct mention
            
    top_indices = similarity.argsort()[::-1][:top]

    results = []
    for idx in top_indices:
        if similarity[idx] < 0.05:
            continue
            
        place = places[idx]
        results.append({
            "name":        place["name"],
            "city":        place["city"],
            "category":    place["category"],
            "description": place["description"],
            "rating":      place["rating"],
            "famous_food": place["famous_food"],
            "similarity":  round(float(similarity[idx]), 3),
        })
    return {"recommended_places": results}


@app.get("/predict_budget")
def predict_budget(days: int, people: int, hotel_type: int):
    """
    Random Forest Regressor — predicts total trip budget.
    hotel_type: 1=Budget, 2=Mid-range, 3=Luxury
    """
    prediction = budget_model.predict([[days, people, hotel_type]])
    total = int(prediction[0])

    # Break budget into categories
    return {
        "estimated_budget": total,
        "breakdown": {
            "hotel":      int(total * 0.38),
            "food":       int(total * 0.22),
            "transport":  int(total * 0.20),
            "activities": int(total * 0.12),
            "misc":       int(total * 0.08),
        },
        "hotel_type": HOTEL_LABELS.get(hotel_type, "Mid-range"),
    }


@app.get("/predict_transport")
def predict_transport(distance: float, budget: float):
    """Random Forest Classifier — predicts best transport mode."""
    prediction = transport_model.predict([[distance, budget]])
    mode = prediction[0]
    meta = TRANSPORT_META.get(mode, {"icon": "🚗", "label": mode, "detail": ""})
    return {
        "transport_mode": mode,
        "icon":  meta["icon"],
        "label": meta["label"],
        "detail": meta["detail"],
    }


@app.get("/plan")
def plan_trip(destination: str, days: int, budget: int,
              style: str, group_size: int, hotel_type: int = 2):
    """
    Master endpoint — calls all ML models and returns a complete itinerary.
    The frontend calls only this one endpoint.

    Parameters:
        destination : city name (matches data.json city field)
        days        : number of travel days
        budget      : user's total budget in ₹
        style       : travel style text (e.g. 'I want adventure')
        group_size  : number of people
        hotel_type  : 1=Budget, 2=Mid-range, 3=Luxury
    """

    # 1. Intent
    intent_vec  = intent_vectorizer.transform([style])
    intent_pred = intent_model.predict(intent_vec)[0]
    intent_conf = round(float(intent_model.predict_proba(intent_vec).max()) * 100, 1)

    # 2. POI Recommendations (TF-IDF cosine on destination + style)
    # STRICTLY filter by destination first!
    dest_lower = destination.lower()
    valid_indices = [i for i, p in enumerate(places) if dest_lower in p["city"].lower() or dest_lower in p["name"].lower()]
    if not valid_indices:
        valid_indices = list(range(len(places)))  # Fallback gracefully
        
    query = f"{destination} {style} {intent_pred}"
    query_vec  = poi_vectorizer.transform([query])
    similarity = cosine_similarity(query_vec, poi_vectors)[0]
    
    valid_similarity = [(i, similarity[i]) for i in valid_indices]
    valid_similarity.sort(key=lambda x: x[1], reverse=True)
    top_indices = [x[0] for x in valid_similarity[:15]]

    pois = []
    for idx in top_indices:
        p = places[idx]
        pois.append({
            "name":        p["name"],
            "loc":         p["city"],
            "hrs":         2,               # default visit duration
            "budget":      500,             # default entry + misc per person
            "score":       round(float(similarity[idx]), 3),
            "famous_food": p["famous_food"],
            "category":    p["category"],
        })

    # TTD Temple Override for Tirupati trips
    if destination.lower() in ["tirupati", "tirumala"]:
        for i, p in enumerate(pois):
            if "venkateswara swamy" in p["name"].lower() or "(ttd)" in p["name"].lower():
                temple = pois.pop(i)
                pois.insert(0, temple)
                break

    # 3. Budget prediction
    budget_pred = budget_model.predict([[days, group_size, hotel_type]])[0]
    budget_total = int(budget_pred)
    budget_breakdown = {
        "hotel":      int(budget_total * 0.38),
        "food":       int(budget_total * 0.22),
        "transport":  int(budget_total * 0.20),
        "activities": int(budget_total * 0.12),
        "misc":       int(budget_total * 0.08),
        "total":      budget_total,
        "fit":        budget >= budget_total,
    }

    # 4. Transport prediction (intercity + local)
    dist = CITY_DISTANCES.get(destination, 300)
    intercity_budget = budget / max(group_size, 1)

    intercity_pred = transport_model.predict([[dist, intercity_budget]])[0]
    local_pred     = transport_model.predict([[5, 200]])[0]
    short_pred     = transport_model.predict([[1, 80]])[0]

    def transport_item(mode, scenario_label):
        meta = TRANSPORT_META.get(mode, {"icon": "🚗", "label": mode, "detail": ""})
        return {
            "mode":   f"{meta['label']} ({scenario_label})",
            "icon":   meta["icon"],
            "detail": meta["detail"],
            "prob":   0.82,    # classifier confidence placeholder
        }

    transport = [
        transport_item(intercity_pred, "Intercity"),
        transport_item(local_pred,     "Local hops"),
        transport_item(short_pred,     "Short hops"),
    ]

    # 5. Hotels — ML ranked list based on hotel_type
    raw_hotels = [h for h in all_hotels if destination.lower() in h.get("city", "").lower() and h.get("type", 2) == hotel_type]
    
    if not raw_hotels:
        # Fallback 1: Ignore hotel_type if none found, just grab any for the city
        raw_hotels = [h for h in all_hotels if destination.lower() in h.get("city", "").lower()]
        
    import random
    # Create a copy so we don't shuffle the global list directly
    raw_hotels = list(raw_hotels)
    random.shuffle(raw_hotels)
    raw_hotels = raw_hotels[:3]
    
    ranked_hotels = []
    for h in raw_hotels:
        # Predict ranking score using ranking_model: [rating, price, dist_center]
        score = ranking_model.predict([[h["r"], h["p"], h["d"]]])[0]
        h["s"] = round(float(score) / 100.0, 2)  # normalize to 0-1 for frontend UI
        ranked_hotels.append(h)
    
    # Sort descending by AI score
    hotels = sorted(ranked_hotels, key=lambda x: x["s"], reverse=True)

    # 6. Timeline DB filtering
    local_foods = [f for f in all_food if destination.lower() in f.get('city', '').lower()]
    local_transport = [t for t in all_transport if destination.lower() in t.get('to', '').lower()]
    
    food_pool = list(local_foods)
    random.shuffle(food_pool)
    food_idx = 0
    
    timeline = []
    poi_pool = list(pois)
    while len(poi_pool) < days * 4 and pois:
        poi_pool.extend(pois)
        
    hotel_pool = list(hotels)
    while len(hotel_pool) < days * 2 and hotels:
        hotel_pool.extend(hotels)
        
    fallback_dinner_hotels = list(hotels) if hotels else list(all_hotels)
    random.shuffle(fallback_dinner_hotels)
    fallback_dinner_idx = 0

    
    for day in range(1, days + 1):
        items = []
        
        if day == 1 and local_transport:
            t = local_transport[0] # Grab the first matching intercity transport
            items.append({"time": "07:00 AM", "title": f"Arrive via {t['operator']}", "sub": f"From {t['from']} to {t['to']} ({t['mode']})", "type": "transport"})
        
        # --- POI 1 ---
        p1 = poi_pool.pop(0) if poi_pool else None
        if p1:
            items.append({"time": "09:00 AM", "title": p1["name"],
                          "sub": f"{p1['loc']} · ~{p1['hrs']}h · ₹{p1['budget']}/person", "type": "poi"})

        # --- POI 2 ---
        p2 = poi_pool.pop(0) if poi_pool else None
        if p2:
            items.append({"time": "11:00 AM", "title": p2["name"],
                          "sub": f"{p2['loc']} · ~{p2['hrs']}h · ₹{p2['budget']}/person", "type": "poi"})

        # --- Lunch at Restaurant ---
        if food_pool:
            lunch_h = food_pool[food_idx % len(food_pool)]["name"]
            lunch_type = food_pool[food_idx % len(food_pool)].get("type", "Local Food")
            food_idx += 1
        elif fallback_dinner_hotels:
            lunch_h = fallback_dinner_hotels[fallback_dinner_idx % len(fallback_dinner_hotels)]["n"]
            lunch_type = "Hotel Food"
            fallback_dinner_idx += 1
        else:
            lunch_h = "City Center Restaurant"
            lunch_type = "Local Food"
            
        items.append({"time": "01:00 PM", "title": "Lunch", "sub": f"at <strong style='color:var(--accent); font-weight:700;'>{lunch_h}</strong> ({lunch_type})", "type": "food"})
            
        # --- POI 3 ---
        p3 = poi_pool.pop(0) if poi_pool else None
        if p3:
            items.append({"time": "03:00 PM", "title": p3["name"],
                          "sub": f"{p3['loc']} · ~{p3['hrs']}h · ₹{p3['budget']}/person", "type": "poi"})

        # --- POI 4 ---
        p4 = poi_pool.pop(0) if poi_pool else None
        if p4:
            items.append({"time": "05:00 PM", "title": p4["name"],
                          "sub": f"{p4['loc']} · ~{p4['hrs']}h · ₹{p4['budget']}/person", "type": "poi"})

        # --- Dinner at Restaurant ---
        if food_pool:
            dinner_h = food_pool[food_idx % len(food_pool)]["name"]
            dinner_type = food_pool[food_idx % len(food_pool)].get("type", "Local Food")
            food_idx += 1
        elif fallback_dinner_hotels:
            dinner_h = fallback_dinner_hotels[fallback_dinner_idx % len(fallback_dinner_hotels)]["n"]
            dinner_type = "Hotel Restaurant"
            fallback_dinner_idx += 1
        else:
            dinner_h = "Grand Heritage Hotel"
            dinner_type = "Hotel Restaurant"
            
        items.append({"time": "08:00 PM", "title": "Dinner", "sub": f"at <strong style='color:var(--accent); font-weight:700;'>{dinner_h}</strong> ({dinner_type})", "type": "food"})
            
        timeline.append({"day": day, "items": items})

    return {
        "intent": {
            "dest":   destination,
            "days":   days,
            "budget": budget,
            "group":  group_size,
            "label":  intent_pred.upper().replace("_", " "),
            "conf":   intent_conf,
        },
        "pois":      pois,
        "budget":    budget_breakdown,
        "transport": transport,
        "hotels":    hotels,
        "timeline":  timeline,
    }

# ── Authentication & DB ────────────────────────────────────────────────────────

SECRET_KEY = "jatayu_ai_secret_key_somu"
ALGORITHM = "HS256"

def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="@Somu5566"
        )
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS jatayu_db")
        conn.database = "jatayu_db"
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(100) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        return conn
    except mysql.connector.Error as err:
        print(f"Error connecting to MySQL: {err}")
        return None

# Initialize DB on startup
get_db_connection()

class RegisterUser(BaseModel):
    name: str
    email: str
    password: str

class LoginUser(BaseModel):
    email: str
    password: str

@app.post("/api/register")
def register(user: RegisterUser):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (user.email,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(user.password.encode('utf-8'), salt).decode('utf-8')
    try:
        cursor.execute("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)", 
                       (user.name, user.email, hashed_password))
        conn.commit()
        return {"message": "User registered successfully"}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        conn.close()

@app.post("/api/login")
def login(user: LoginUser):
    conn = get_db_connection()
    if not conn:
        raise HTTPException(status_code=500, detail="Database connection failed")
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (user.email,))
    db_user = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if not db_user or not bcrypt.checkpw(user.password.encode('utf-8'), db_user['password_hash'].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Invalid email or password")
        
    token_data = {"sub": db_user['email'], "name": db_user['name'], "exp": datetime.utcnow() + timedelta(days=1)}
    access_token = jwt.encode(token_data, SECRET_KEY, algorithm=ALGORITHM)
    
    return {"access_token": access_token, "token_type": "bearer", "user": {"name": db_user['name'], "email": db_user['email']}}
