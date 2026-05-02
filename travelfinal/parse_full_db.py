import pandas as pd
import json
import random
import re

file = 'R_and_D_V2.xlsx'

def clean_city(text):
    text = str(text).strip()
    if not text or text.lower() == 'nan': return None
    
    # Exclude strings that look like structural rows
    if any(x in text.lower() for x in ['sheet', 'budget', 'restaurant', 'sightseeing', 'serial', 's no', 'address', 'location', 'hotel', 'food', 'type', 'rating', 'time', 'date', 'cost', 'price']):
        return None
        
    if '(' in text: text = text.split('(')[0]
    if '/' in text: text = text.split('/')[-1]
    
    low = text.lower()
    if 'draksharamam' in low: return 'Draksharamam'
    if 'horsley' in low: return 'Horsley Hills'
    if 'papikondalu' in low: return 'Papikondalu'
    if 'hyderabad' in low: return 'Hyderabad'
    if 'vizag' in low or 'visakhapatnam' in low: return 'Visakhapatnam'
    if 'vijayawada' in low: return 'Vijayawada'
    return text.strip().title()

def parse_sheet(sheet_name, item_type):
    df = pd.read_excel(file, sheet_name=sheet_name, header=None)
    items = []
    
    current_city = "Unknown"
    
    for r_idx in range(len(df)):
        row = df.iloc[r_idx]
        row_str = " ".join([str(x).lower() for x in row.values])
        
        # Detect header row by 'serial no', 's no', 's.no'
        is_header = False
        for cell in row.values:
            c_str = str(cell).lower().replace(' ', '').replace('.', '')
            if c_str in ['serialno', 'sno', 'sn0', 'sino']:
                is_header = True
                break
                
        # Sightseeing Papikondalu has 'Location,Hotel/Resort Name,Type' (no Serial No)
        if 'location' in row_str and 'name' in row_str and not is_header:
             is_header = True
                
        if is_header:
            # Find City from preceding rows
            found_city = False
            for back_idx in range(r_idx-1, max(-1, r_idx-4), -1):
                prev_row = df.iloc[back_idx]
                cands = [str(x).strip() for x in prev_row.values if str(x).strip() and str(x).strip().lower() != 'nan']
                for cand in cands:
                    c = clean_city(cand)
                    if c and len(c) > 2:
                        current_city = c
                        found_city = True
                        break
                if found_city:
                    break
            
            header_row = [str(x).lower().strip() for x in row.values]
            
            # Find name columns (can be multiple for horizontal tables)
            name_cols = []
            for c, val in enumerate(header_row):
                if item_type == 'hotel' and 'hotel' in val and 'name' in val: name_cols.append(c)
                elif item_type == 'food' and ('restaurant' in val or 'food option' in val or "popular dish" in val) and 'name' in val: name_cols.append(c)
                elif item_type == 'poi' and 'place name' in val: name_cols.append(c)
                elif item_type == 'transport' and ('operator' in val or 'mode' in val): name_cols.append(c)
                
            # fallback for food/hotel if specific names aren't found
            if not name_cols:
                for c, val in enumerate(header_row):
                    if 'name' in val: name_cols.append(c)
                    
            if not name_cols: continue
            
            # Iterate data rows until next block or empty row limit
            empty_count = 0
            for d_idx in range(r_idx + 1, len(df)):
                drow_raw = df.iloc[d_idx].values
                drow = [str(x).strip() for x in drow_raw]
                row_joined = "".join(drow).lower()
                
                if not row_joined.replace('nan', ''):
                    empty_count += 1
                    if empty_count > 3: break # end of block
                    continue
                else:
                    empty_count = 0
                    
                if 'serial no' in row_joined or 's no' in row_joined or 'sheet 1' in row_joined:
                    break # hit next block
                    
                # Process horizontal blocks
                for name_c in name_cols:
                    if name_c >= len(drow): continue
                    name = drow[name_c]
                    if not name or name.lower() in ['nan', 'none']: 
                        continue
                        
                    # Heuristic cleanup for misaligned Excel columns
                    if 'km to ' in name.lower() or '₹' in name or (name.endswith(')') and 'excellent' in name.lower()):
                        real_name = ""
                        for scan_i in range(name_c - 1, -1, -1):
                            if drow[scan_i] and drow[scan_i].lower() != 'nan':
                                real_name = drow[scan_i]
                                break
                        if real_name:
                            name = real_name
                        else:
                            continue
                            
                    # Extract associated cost/price
                    cost = 1500 if item_type == 'hotel' else 300
                    for c_idx in range(name_c+1, min(len(header_row), name_c+10)):
                        if 'cost' in header_row[c_idx] or 'price' in header_row[c_idx] or 'fee' in header_row[c_idx]:
                            cv = str(drow_raw[c_idx]).replace(',', '')
                            nums = re.findall(r'\d+', cv)
                            if nums:
                                cost = int(nums[0])
                            break
                            
                    # Extract address/location
                    addr = current_city
                    for c_idx in range(max(0, name_c-3), min(len(header_row), name_c+4)):
                        if c_idx == name_c: continue
                        h = header_row[c_idx]
                        if 'address' in h or 'location' in h or 'area' in h:
                            if drow[c_idx] and drow[c_idx].lower() != 'nan':
                                addr = drow[c_idx]
                            break
                            
                    if item_type == 'hotel':
                        htype = 1 if cost <= 1500 else (2 if cost <= 4000 else 3)
                        items.append({
                            "n": name,
                            "a": addr,
                            "r": round(random.uniform(4.0, 4.8), 1),
                            "p": cost,
                            "d": 2.0,
                            "type": htype,
                            "city": current_city
                        })
                    elif item_type == 'food':
                        items.append({
                            "name": name,
                            "city": current_city,
                            "type": "Casual"
                        })
    return items

print("Parsing Accommodation...")
hotels = parse_sheet('Accommodation', 'hotel')

print("Parsing Food...")
foods = parse_sheet('Food', 'food')

with open('hotels.json', 'w', encoding='utf-8') as f:
    json.dump(hotels, f, ensure_ascii=False, indent=2)
    
with open('food.json', 'w', encoding='utf-8') as f:
    json.dump(foods, f, ensure_ascii=False, indent=2)

print(f"Extracted {len(hotels)} hotels and {len(foods)} foods.")
