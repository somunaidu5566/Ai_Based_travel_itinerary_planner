import pandas as pd
import json

xl = pd.ExcelFile('R_and_D_V1.xlsx')
result = {}
for sheet in xl.sheet_names:
    df = pd.read_excel('R_and_D_V1.xlsx', sheet_name=sheet, header=None, nrows=10)
    data = df.fillna('').astype(str).values.tolist()
    # Keep only non-empty rows and limit columns to first 15 for preview
    clean_data = []
    for row in data:
        row_clean = [str(x).strip() for x in row[:15]]
        if any(row_clean):
            clean_data.append(row_clean)
    result[sheet] = clean_data

with open('excel_preview.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
print("Preview written to excel_preview.json")
