import pandas as pd
import json

df_acc = pd.read_excel('R_and_D_V1.xlsx', sheet_name='Accommodation', header=3)
hotels = []
for idx, row in df_acc.iterrows():
    name = str(row.get('Hotel Name', '')).strip()
    if not name or name.lower() in ['nan', 'none', '', 'hotel name']:
        continue
    cost = str(row.get('Cost per Night', '0')).replace(',', '').strip()
    try:
        cost = int(float(cost))
    except:
        cost = 1500
    addr = str(row.get('Address', 'City Centre')).strip()
    if addr.lower() == 'nan': addr = 'City Centre'
    
    if cost <= 1500:
        htype = 1
    elif cost <= 4000:
        htype = 2
    else:
        htype = 3
        
    hotels.append({"n": name, "a": addr, "r": 4.2, "p": cost, "d": 2.0, "type": htype})

with open('hotels.json', 'w', encoding='utf-8') as f:
    json.dump(hotels, f, ensure_ascii=False, indent=2)
print(f"Extracted {len(hotels)} real hotels.")
