import pandas as pd

file_path = "c:/Users/somu5/Downloads/final_no_auth/R_and_D_V1.xlsx"

try:
    xl = pd.ExcelFile(file_path)
    print("Sheets available:", xl.sheet_names)
    
    for sheet_name in xl.sheet_names:
        print(f"\n{'='*50}")
        print(f"SHEET: {sheet_name}")
        
        # Read sheet, dropping completely empty columns and rows
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        df.dropna(how='all', axis=1, inplace=True)
        df.dropna(how='all', axis=0, inplace=True)
        
        # In many messy excel files, the real header is a few rows down.
        # Let's print the first 5 rows to see what it looks like.
        print("\n--- First 5 rows ---")
        print(df.head(5).to_string())
        
        print(f"\nTotal rows (non-empty): {len(df)}")
        print(f"Columns (non-empty): {list(df.columns)}")
except Exception as e:
    print(f"Error: {e}")
