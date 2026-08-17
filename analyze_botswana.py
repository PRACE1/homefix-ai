import json
from collections import Counter

def analyze_global_intelligence(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    print(f"Total Global Startups: {len(data)}")
    
    categories = Counter()
    regions = Counter()
    themes = Counter()
    
    # Botswana synergy keywords
    botswana_synergy_keywords = {
        "solar_pv": ["solar", "photovoltaic", "pv"],
        "battery_storage": ["battery", "storage", "bess", "lithium", "cobalt"],
        "minerals_mining": ["mining", "minerals", "copper", "nickel", "extraction", "processing", "refining"],
        "grid_modernization": ["grid", "microgrid", "transmission", "utility", "vpp"],
        "offgrid_industrial": ["off-grid", "offgrid", "remote power", "diesel replacement"]
    }
    
    synergy_counts = {k: 0 for k in botswana_synergy_keywords}
    
    for item in data:
        categories[item.get("energy_category", "unknown")] += 1
        regions[item.get("region", "unknown")] += 1
        
        text = str(item.get("description", "") + " " + item.get("industry", "")).lower()
        
        for k, v_list in botswana_synergy_keywords.items():
            if any(w in text for w in v_list):
                synergy_counts[k] += 1
                
    print("\n--- GLOBAL STARTUP CATEGORIES ---")
    for k, v in categories.most_common():
        print(f"{k}: {v}")
        
    print("\n--- REGIONAL DISTRIBUTION ---")
    for k, v in regions.most_common():
        print(f"{k}: {v}")
        
    print("\n--- BOTSWANA SYNERGY OVERLAP (Out of 563) ---")
    for k, v in synergy_counts.items():
        print(f"{k}: {v}")

if __name__ == "__main__":
    import glob
    files = glob.glob("output/energy_targets_*.json")
    if files:
        # Use the latest file
        latest_file = max(files, key=lambda f: f)
        analyze_global_intelligence(latest_file)
    else:
        print("No JSON files found in output/")
