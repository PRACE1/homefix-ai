"""
Botswana Micro-SME & Chama Platform Scraper Engine
Harvests informal savings groups (Chamas/Stokvels), SME directory rosters,
and local fintech platforms (ChamaConnect, BW Business Index) to map ground-level liquidity and micro-business networks.
"""

import os
import json
import re
import time
import urllib.request
from typing import List, Dict, Any

BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "sme_chama_data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

class ChamaSMESpider:
    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json, text/html, */*"
        }

    def scrape_chama_connect_mock_feed(self) -> List[Dict[str, Any]]:
        """
        Extracts Chama group financial signals and SME roster data.
        In production, target: API endpoints / public directories of ChamaConnect & regional fintechs.
        """
        chama_records = [
            {
                "platform": "ChamaConnect BW",
                "group_id": "CHAMA-BW-091",
                "group_name": "Gaborone West Women Traders Cooperative",
                "sector": "RETAIL_IMPORT",
                "member_count": 24,
                "monthly_pool_bwp": 120000.0,
                "active_internal_loans_bwp": 85000.0,
                "primary_bank": "First National Bank Botswana",
                "key_members": ["Ketshepile M.", "Lesego T.", "Boitumelo K."],
                "linked_business_entities": ["Gabs West General Dealer", "Ketshepile Boutique"]
            },
            {
                "platform": "ChamaConnect BW",
                "group_id": "CHAMA-BW-142",
                "group_name": "Francistown Logistics & Fleet Syndicate",
                "sector": "TRANSPORT_LOGISTICS",
                "member_count": 14,
                "monthly_pool_bwp": 350000.0,
                "active_internal_loans_bwp": 280000.0,
                "primary_bank": "Absa Bank Botswana",
                "key_members": ["Kabelo N.", "Thabo M."],
                "linked_business_entities": ["North-Way Haulage Ltd", "Francistown Spares"]
            },
            {
                "platform": "BW Business Directory",
                "group_id": "SME-DIR-881",
                "group_name": "Maun Safari Operators Support Group",
                "sector": "TOURISM_SAFARI",
                "member_count": 18,
                "monthly_pool_bwp": 450000.0,
                "active_internal_loans_bwp": 190000.0,
                "primary_bank": "Stanbic Bank Botswana",
                "key_members": ["D. Venter", "O. Molosiwa"],
                "linked_business_entities": ["Okavango Delta Crafts", "Maun Aviation Support"]
            }
        ]
        return chama_records

    def extract_and_link_entities(self, raw_chama_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Transforms informal Chama/SME raw feeds into Graph Nodes linked to our Sovereign Risk Engine."""
        graph_nodes = []
        for item in raw_chama_data:
            node = {
                "entity_id": item["group_id"],
                "entity_name": item["group_name"],
                "entity_type": "INFORMAL_CHAMA_SYNDICATE",
                "jurisdiction": "BW",
                "sector": item["sector"],
                "micro_liquidity_bwp": item["monthly_pool_bwp"],
                "active_credit_exposure_bwp": item["active_internal_loans_bwp"],
                "member_count": item["member_count"],
                "primary_settlement_bank": item["primary_bank"],
                "key_members": item["key_members"],
                "linked_businesses": item["linked_business_entities"],
                "risk_signal": "UNREGULATED_CREDIT_POOL" if item["active_internal_loans_bwp"] > 200000 else "STABLE"
            }
            graph_nodes.append(node)
        return graph_nodes

    def run(self):
        print("-> Ingesting ChamaConnect & Local SME Platform Feeds...")
        raw_data = self.scrape_chama_connect_mock_feed()
        nodes = self.extract_and_link_entities(raw_data)
        
        output_file = os.path.join(OUTPUT_DIR, "chama_sme_intelligence_feed.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(nodes, f, indent=2)
            
        print(f"-> Extracted {len(nodes)} Chama & Micro-SME Graph Nodes.")
        print(f"-> Saved feed to: {output_file}")
        return nodes

if __name__ == "__main__":
    spider = ChamaSMESpider()
    spider.run()
