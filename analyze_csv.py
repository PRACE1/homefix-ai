import pandas as pd
import json

def analyze_dataset(file_path):
    df = pd.read_csv(file_path)
    
    # 1. Data Overview
    total_rows = len(df)
    columns = list(df.columns)
    missing_data = df.isnull().sum().to_dict()
    empty_strings = (df == "").sum().to_dict()
    
    for k, v in empty_strings.items():
        missing_data[k] = missing_data.get(k, 0) + v
        
    print("=== DATA OVERVIEW ===")
    print(f"Total Rows: {total_rows}")
    print(f"Columns: {columns}")
    print("Missing Data (Nulls or Empty Strings):")
    for col, count in missing_data.items():
        if count > 0:
            print(f"  - {col}: {count} missing ({round(count/total_rows*100, 2)}%)")
            
    # 2. Categorization & Positioning
    print("\n=== CATEGORY DISTRIBUTION ===")
    if 'energy_category' in df.columns:
        print(df['energy_category'].value_counts())
        
    if 'stage' in df.columns:
        print("\n=== STAGE DISTRIBUTION ===")
        print(df['stage'].value_counts().head(10))
        
    if 'energy_threat_score' in df.columns:
        print("\n=== SCORE DISTRIBUTION ===")
        print(df['energy_threat_score'].describe())
        
        print("\n=== TOP 5 HIGHEST SCORES ===")
        top_5 = df.sort_values('energy_threat_score', ascending=False).head(5)
        for _, row in top_5.iterrows():
            print(f"{row['name']} ({row['energy_category']}): Score {row['energy_threat_score']}")
            
    # Write to a file so we can read it back easily
    with open("analysis_summary.txt", "w") as f:
        f.write(f"Total Rows: {total_rows}\n")
        f.write(f"Columns: {columns}\n")
        f.write(f"Missing Data: {missing_data}\n")
        f.write(f"Category Distribution:\n{df['energy_category'].value_counts().to_string()}\n")
        f.write(f"Stage Distribution:\n{df['stage'].value_counts().head(10).to_string()}\n")
        f.write(f"Score Distribution:\n{df['energy_threat_score'].describe().to_string()}\n")
        
if __name__ == "__main__":
    analyze_dataset("output/energy_targets_na.csv")
