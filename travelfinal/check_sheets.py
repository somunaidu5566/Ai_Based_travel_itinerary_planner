import pandas as pd
import json

file_path = "c:/Users/somu5/Downloads/final_no_auth/R_and_D_V1.xlsx"

try:
    xl = pd.ExcelFile(file_path)
    schema = {}
    for sheet in xl.sheet_names:
        df = pd.read_excel(xl, sheet_name=sheet)
        df.dropna(how='all', axis=1, inplace=True)
        df.dropna(how='all', axis=0, inplace=True)
        # Often the first row contains columns if they were un-named
        cols = list(df.columns)
        first_row = df.head(1).fillna("").to_dict(orient='records')
        schema[sheet] = {
            "columns": [str(c) for c in cols[:20]],
            "first_row": first_row[0] if first_row else {}
        }
    with open("c:/Users/somu5/Downloads/final_no_auth/schema.json", "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)
    print("Schema saved to schema.json")
except Exception as e:
    print(f"Error: {e}")
