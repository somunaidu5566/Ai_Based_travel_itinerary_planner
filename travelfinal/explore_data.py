import pandas as pd
import json

file_path = "c:/Users/somu5/Downloads/final_no_auth/R_and_D_V1.xlsx"

try:
    df_dict = pd.read_excel(file_path, sheet_name=None)
    output = {}
    for sheet, df in df_dict.items():
        output[sheet] = {
            "columns": df.columns.tolist(),
            "row_count": len(df),
            "sample_row": df.head(1).fillna("").to_dict(orient="records")[0] if not df.empty else {}
        }
    with open("exploration_results.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print("Successfully wrote to exploration_results.json")
except Exception as e:
    print(f"Error reading excel: {e}")
