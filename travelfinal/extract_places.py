import pandas as pd
import json

df = pd.read_excel('R_and_D_V1.xlsx', sheet_name='Client', header=None)
# columns 7, 8, 14 are Destination, Sub-Destinations, Worked place
cols_with_places = df.iloc[2:, [7, 8, 14]].fillna('').astype(str).values.tolist()
places = set()
for row in cols_with_places:
    for x in row:
        val = str(x).strip()
        if val and val.lower() not in ['destination', 'sub-destinations', 'worked place', 'n/a', 'worked', 'place']:
            # Also handle things like 'Vijayawads,Ongole,'
            for part in val.split(','):
                part = part.strip()
                if part and part.lower() != 'n/a':
                    places.add(part)

with open('extracted_places.json', 'w', encoding='utf-8') as f:
    json.dump(sorted(list(places)), f, indent=2)
