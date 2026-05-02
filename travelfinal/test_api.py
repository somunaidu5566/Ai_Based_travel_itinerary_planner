import json
from app import plan_trip, predict_intent, recommend_places, predict_budget, predict_transport

print("--- Testing /predict_intent ---")
print(predict_intent("I want an adventure trip"))

print("\n--- Testing /recommend_places ---")
print(recommend_places("Tirupati spiritual", top=2))

print("\n--- Testing /predict_budget ---")
print(predict_budget(3, 2, 2))

print("\n--- Testing /predict_transport ---")
print(predict_transport(15, 600))

print("\n--- Testing /plan ---")
res = plan_trip(
    destination="Tirupati",
    days=3,
    budget=15000,
    style="I want to visit famous temples",
    group_size=4,
    hotel_type=2
)
print(json.dumps({k: v for k, v in res.items() if k != 'timeline'}, indent=2))
print(f"Timeline Days Generated: {len(res['timeline'])}")

print("\nSUCCESS!")
