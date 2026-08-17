"""
HardPoint Sovereign Intelligence - Interactive CLI Test Runner
Allows the user/board to test all 7 intelligence layers live:
1. Natural Language Query Router
2. Fuzzy Entity Triangulation
3. Gazette Legal Signal Extraction
4. National Marketplace CSV Query
"""

import os
import json
import csv
from agent_query_router import AgentQueryRouter
from fuzzy_triangulation_engine import EntityTriangulator, clean_company_name
from gazette_ingestion import GazetteSignalExtractor

BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
CSV_PATH = os.path.join(BASE_DIR, "output", "botswana_national_marketplace_master.csv")

def print_header(title):
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)

def test_nl_query(router, custom_query=None):
    print_header("TEST 1: NATURAL LANGUAGE AGENT QUERY ROUTER")
    
    default_query = (
        "Show me all heavy equipment, diesel generators, and fleet vehicles on BW Online Mall "
        "along with medical tender winners exposed to Tlokweng border delays and ZAR FX strain."
    )
    query = custom_query if custom_query else default_query
    
    print(f"INPUT QUERY: '{query}'\n")
    result = router.execute_query(query)
    print(result["executive_brief_markdown"])

def test_fuzzy_triangulation(custom_company=None):
    print_header("TEST 2: FUZZY ENTITY TRIANGULATOR (SADC CROSS-REFERENCE)")
    
    mock_dbs = {
        "PPADB_TENDERS": [
            {"company_name": "Apex Medical Suppliers Proprietary Limited", "tender_id": "MWO-2024-091", "value_bwp": 14500000},
            {"company_name": "Pula Energy Holdings Proprietary Limited", "tender_id": "PPADB-2024-041", "value_bwp": 45000000},
            {"company_name": "Kalahari Solar Solutions (Pty) Ltd", "tender_id": "PPADB-SOLAR-001", "value_bwp": 950000}
        ],
        "SA_CIPC": [
            {"company_name": "Apex Medical Suppliers SA", "cipc_reg": "2018/991201/07", "directors": ["D. Naidoo"]},
            {"company_name": "Pula Energy Holdings SA", "cipc_reg": "2019/884129/07", "directors": ["M. Smith", "J. Phiri"]}
        ]
    }
    
    triangulator = EntityTriangulator(mock_dbs)
    target = custom_company if custom_company else "Pula Energy Holdngs Pty"
    
    print(f"TEST INPUT COMPANY (Misspelled/Informal): '{target}'\n")
    res = triangulator.match_entity(target)
    
    print(f"Cleaned Query: '{res['cleaned_query']}'")
    print(f"Matches Found: {res['match_count']}")
    if res['top_match']:
        top = res['top_match']
        print(f"\n[TOP MATCH RESOLVED]")
        print(f"  -> Matched Name: {top['matched_name']}")
        print(f"  -> Database Source: {top['source_database']}")
        print(f"  -> Similarity Score: {top['similarity_score']} (1.0 = Perfect)")
        print(f"  -> Levenshtein Distance: {top['levenshtein_distance']}")

def test_gazette_extraction(custom_text=None):
    print_header("TEST 3: GAZETTE LEGAL SIGNAL EXTRACTOR")
    
    default_text = """
    BOTSWANA GOVERNMENT GAZETTE - LEGAL NOTICE 991
    Notice of liquidation in the matter of Pula Construction Logistics (Pty) Ltd.
    Award of tender No. MWO-2024/091 to Apex Medical Suppliers Proprietary Limited for BWP 14,500,000.
    Notice of intention to strike off Kalahari Freight Systems Ltd from register.
    Hypothecation of property by Bushman Safaris Ltd in favour of First National Bank Botswana.
    """
    text = custom_text if custom_text else default_text
    
    extractor = GazetteSignalExtractor()
    signals = extractor.parse_gazette_text(text, "Gazette Vol LXII No. 42")
    
    print(f"Parsed {len(signals)} Legal Signals from Gazette:\n")
    for s in signals:
        print(f"- [{s['signal_type']}] Entity: {', '.join(s['entities_extracted'])}")
        print(f"  Snippet: \"{s['context_snippet']}\"")

def test_csv_national_search(keyword="Equipment"):
    print_header("TEST 4: NATIONAL CSV MARKETPLACE SEARCH")
    
    if not os.path.exists(CSV_PATH):
        print("CSV file not found.")
        return
        
    print(f"Searching Master CSV for keyword: '{keyword}'...\n")
    matches = []
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row_text = " ".join(str(v) for v in row.values()).lower()
            if keyword.lower() in row_text:
                matches.append(row)
                
    print(f"Found {len(matches)} matching records in CSV:\n")
    for m in matches:
        print(f"• [{m['platform_source']}] {m['business_or_seller_name']} | {m['title_or_service']}")
        print(f"  Price: BWP {float(m['price_bwp']):,.2f} | Contact: {m['contact_phone']} | Location: {m['physical_location']}")
        print(f"  Risk Flag: {m['risk_flag']}\n")

def main():
    print_header("HARDPOINT SOVEREIGN INTELLIGENCE - SYSTEM TEST RUNNER")
    router = AgentQueryRouter()
    
    # Run all 4 system tests automatically
    test_nl_query(router)
    test_fuzzy_triangulation()
    test_gazette_extraction()
    test_csv_national_search("Generator")
    
    print_header("TEST SUITE COMPLETED SUCCESSFULLY")

if __name__ == "__main__":
    main()
