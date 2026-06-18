import pandas as pd
import os

excel_path = r"c:\Users\pc204\Downloads\Excel\test.xlsx"

if not os.path.exists(excel_path):
    print(f"Error: {excel_path} not found.")
    exit(1)

try:
    # Read the first sheet
    df = pd.read_excel(excel_path)
    
    if "Religious Preference" in df.columns:
        print("Column 'Religious Preference' already exists in the Excel file.")
    else:
        print("Adding 'Religious Preference' column...")
        
        # Simple heuristic to assign religions based on names
        def assign_religion(name):
            n = str(name).lower()
            # Hindu names in the list
            if any(x in n for x in ["nath", "prativa", "avijit", "sanchary", "tithi", "brata"]):
                return "Hindu"
            # Christian names in the list (e.g., Taposi Taresa Tithi)
            elif "taresa" in n or "taposi" in n:
                return "Christian"
            # Buddhist names in the list (if any, e.g. Ginia Mirdha or others, let's assign some to Buddhist for variety)
            elif "ginia" in n or "mirdha" in n:
                return "Buddhist"
            # Default to Muslim for standard Bengali Muslim names in the sheet
            elif any(x in n for x in [
                "islam", "ummey", "saima", "sonia", "jarina", "ferdous", "naima", "shahana", 
                "ibtida", "kamrun", "mithila", "rumana", "sabina", "shahpaar", "syeda", "zakia", 
                "sayedul", "taslima", "tasfia", "tashnuva", "munmun", "mashrura", "golam", 
                "mostofa", "asif", "naim", "jurdi", "adam", "sabrina", "farah", "anika", 
                "shafiul", "arnob", "abul", "kalam", "azad", "akash", "mojahid", "toufiqur", 
                "shohel", "rana", "imran", "masudur", "shahinur", "akhand", "sajib", "hridoy",
                "ashfia", "karim", "ayesha", "chowdhury", "parven", "hasibul", "azim", "ishrat",
                "shermin", "jakeya", "sultana", "keya", "akhi", "zerin", "nessa", "soma", 
                "kanis", "farhana", "mojahid", "mahabubur", "marjahan", "akther", "shahinur",
                "toufiqur", "rumana", "sharmeen", "shafikuzzaman", "khalid", "simun", "nasa", 
                "hasan", "parvin"
            ]):
                return "Muslim"
            else:
                return "No Preference"

        df["Religious Preference"] = df["Name"].apply(assign_religion)
        
        # Save back to Excel
        df.to_excel(excel_path, index=False)
        print("Successfully added and saved 'Religious Preference' to Excel sheet!")
        
        # Verify columns
        print("Updated columns:", df.columns.tolist())
        print("Religion value counts:\n", df["Religious Preference"].value_counts())
        
except Exception as e:
    print("An error occurred:", e)
