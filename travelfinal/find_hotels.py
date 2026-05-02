import pandas as pd

file_path = "c:/Users/somu5/Downloads/final_no_auth/R_and_D_V1.xlsx"
keywords = ["hotel", "resort", "inn", "room", "price", "accommodation", "stay"]

try:
    xl = pd.ExcelFile(file_path)
    found = False
    for sheet in xl.sheet_names:
        df = pd.read_excel(xl, sheet_name=sheet).astype(str)
        # Search entire dataframe
        mask = df.apply(lambda col: col.str.contains('|'.join(keywords), case=False, na=False))
        rows_with_match = df[mask.any(axis=1)]
        if not rows_with_match.empty:
            found = True
            print(f"\n--- Found in Sheet: {sheet} ---")
            print(f"Number of rows with keywords: {len(rows_with_match)}")
            print("First few matches:")
            print(rows_with_match.head(3).to_string())
    
    if not found:
        print("No keywords found anywhere!")
except Exception as e:
    print(e)
