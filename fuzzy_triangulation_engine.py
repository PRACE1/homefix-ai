"""
Botswana Multi-Source Entity Triangulation & Fuzzy Linkage Engine
Bypasses CIPA data rot using SADC regional cross-referencing, suffix-stripping,
and string-distance metrics (Jaro-Winkler & Levenshtein).
"""

import re
from typing import List, Dict, Any, Optional

# Standard corporate entity suffixes in SADC / Botswana / SA / Namibia / Zambia
CORPORATE_SUFFIXES = [
    r"\bpty\b", r"\bltd\b", r"\blimited\b", r"\bproprietary\b",
    r"\binc\b", r"\bcorp\b", r"\bco-operative\b", r"\bcoop\b",
    r"\bt/a\b", r"\btrading as\b", r"\bholdings\b", r"\bgroup\b",
    r"\bbotswana\b", r"\bsa\b", r"\bnamibia\b"
]

def clean_company_name(name: str) -> str:
    """Strips legal suffixes, punctuation, and standardizes whitespace for exact matching."""
    text = name.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    for suffix in CORPORATE_SUFFIXES:
        text = re.sub(suffix, "", text)
    return " ".join(text.split())

def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculates Levenshtein distance between two normalized company names."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    return previous_row[-1]

def jaro_winkler_similarity(s1: str, s2: str) -> float:
    """Jaro-Winkler similarity optimized for corporate entity name matching (0.0 to 1.0)."""
    if s1 == s2:
        return 1.0
    
    len1, len2 = len(s1), len(s2)
    if len1 == 0 or len2 == 0:
        return 0.0

    match_distance = (max(len1, len2) // 2) - 1
    if match_distance < 0:
        match_distance = 0

    s1_matches = [False] * len1
    s2_matches = [False] * len2
    matches = 0
    transpositions = 0

    for i in range(len1):
        start = max(0, i - match_distance)
        end = min(i + match_distance + 1, len2)
        for j in range(start, end):
            if s2_matches[j]:
                continue
            if s1[i] == s2[j]:
                s1_matches[i] = True
                s2_matches[j] = True
                matches += 1
                break

    if matches == 0:
        return 0.0

    k = 0
    for i in range(len1):
        if not s1_matches[i]:
            continue
        while not s2_matches[k]:
            k += 1
        if s1[i] != s2[k]:
            transpositions += 1
        k += 1

    jaro = (matches / len1 + matches / len2 + (matches - transpositions / 2) / matches) / 3.0

    # Winkler prefix scale factor
    prefix_len = 0
    for i in range(min(4, min(len1, len2))):
        if s1[i] == s2[i]:
            prefix_len += 1
        else:
            break

    return jaro + prefix_len * 0.1 * (1.0 - jaro)

class EntityTriangulator:
    def __init__(self, secondary_databases: Dict[str, List[Dict[str, Any]]]):
        """
        secondary_databases expects data from:
        - 'PPADB': Public procurement tender records
        - 'BURS': Customs/tax records
        - 'SA_CIPC': South African company registry
        - 'NAM_BIPA': Namibian port/company registry
        """
        self.databases = secondary_databases

    def match_entity(self, target_raw_name: str, threshold: float = 0.85) -> Dict[str, Any]:
        """Triangulates raw/broken company name across non-CIPA institutional databases."""
        cleaned_target = clean_company_name(target_raw_name)
        matches = []

        for db_name, records in self.databases.items():
            for record in records:
                db_entity_name = record.get("company_name", "")
                cleaned_db_name = clean_company_name(db_entity_name)
                
                score = jaro_winkler_similarity(cleaned_target, cleaned_db_name)
                lev_dist = levenshtein_distance(cleaned_target, cleaned_db_name)

                if score >= threshold or lev_dist <= 2:
                    matches.append({
                        "source_database": db_name,
                        "matched_name": db_entity_name,
                        "raw_record": record,
                        "similarity_score": round(score, 4),
                        "levenshtein_distance": lev_dist
                    })

        # Sort matches by highest confidence score
        matches.sort(key=lambda x: x["similarity_score"], reverse=True)

        return {
            "query_name": target_raw_name,
            "cleaned_query": cleaned_target,
            "match_count": len(matches),
            "top_match": matches[0] if matches else None,
            "all_matches": matches
        }

# Example Testing Ground
if __name__ == "__main__":
    # Mock secondary database records
    mock_databases = {
        "PPADB_TENDERS": [
            {"company_name": "Pula Energy Holdings Proprietary Limited", "tender_id": "PPADB-2024-091", "value_bwp": 45000000},
            {"company_name": "Kalahari Mining Logistics Co", "tender_id": "PPADB-2023-112", "value_bwp": 12000000}
        ],
        "SA_CIPC": [
            {"company_name": "Pula Energy Holdings SA", "cipc_reg": "2019/884129/07", "directors": ["M. Smith", "J. Phiri"]},
            {"company_name": "Kalahari Mining Logistics (Pty) Ltd", "cipc_reg": "2015/091442/07", "directors": ["A. Botha"]}
        ]
    }

    triangulator = EntityTriangulator(mock_databases)

    # Test broken/misspelled input (e.g. from CIPA or fuzzy web scrape)
    test_queries = [
        "Pula Energy Holdngs Pty",
        "Kalahari Minng Logistics",
        "NonExistent Company Ltd"
    ]

    print("=== FUZZY ENTITY TRIANGULATION RESULTS ===")
    for query in test_queries:
        result = triangulator.match_entity(query)
        print(f"\nQuery: '{result['query_name']}'")
        if result["top_match"]:
            match = result["top_match"]
            print(f" -> MATCHED: '{match['matched_name']}' in [{match['source_database']}]")
            print(f" -> Similarity Score: {match['similarity_score']} | Levenshtein Distance: {match['levenshtein_distance']}")
        else:
            print(" -> NO MATCH FOUND")
