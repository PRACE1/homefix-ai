"""
Botswana Master Supply Chain & Trade Graph Engine
Maps out the end-to-end supply chains, trade corridors, border entry chokepoints,
upstream source countries, and downstream buyer networks for every company sector in Botswana.

Outputs:
1. CSV Dataset: output/botswana_master_supply_chain_graph.csv
2. Graph JSON:  output/botswana_supply_chain_graph.json
"""

import os
import csv
import json
import re
from typing import List, Dict, Any

BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

CSV_INPUT_PATH = os.path.join(OUTPUT_DIR, "botswana_all_companies_deep_crawl.csv")
CSV_OUTPUT_PATH = os.path.join(OUTPUT_DIR, "botswana_master_supply_chain_graph.csv")
JSON_OUTPUT_PATH = os.path.join(OUTPUT_DIR, "botswana_supply_chain_graph.json")

# Deterministic Trade Logistics & Supply Chain Rules Engine for Botswana Economy
SECTOR_SUPPLY_CHAIN_MAPPING = {
    "Medical Aid": {
        "upstream_source_country": "South Africa / Germany / India",
        "primary_origin_hub": "Gauteng Distribution Hub & Durban Port (SA)",
        "border_chokepoint": "Tlokweng / Kopfontein OSBP",
        "transit_corridor": "North-South Trade Corridor",
        "primary_logistics_mode": "Refrigerated Road Freight (Cold Chain)",
        "downstream_buyer_network": "Ministry of Health, CMS, Private Hospitals (Bomaid, Pula Med)",
        "bottleneck_risk": "CRITICAL"
    },
    "Motor Vehicle Dealers": {
        "upstream_source_country": "Japan / South Africa / Germany",
        "primary_origin_hub": "Durban Port (SA) & Rosslyn Automotive Hub (Pretoria)",
        "border_chokepoint": "Pioneer Gate / Ramatlabama",
        "transit_corridor": "Trans-Kalahari & N1/A1 Corridor",
        "primary_logistics_mode": "Multi-Car Carrier Road Haulage",
        "downstream_buyer_network": "State Fleet Tenders (CTO), Commercial Transport Firms, Retail Buyers",
        "bottleneck_risk": "HIGH"
    },
    "Building Materials Supplies": {
        "upstream_source_country": "South Africa / Zambia",
        "primary_origin_hub": "Pretoria / Rustenburg Cement & Steel Mills (SA)",
        "border_chokepoint": "Tlokweng / Ramatlabama",
        "transit_corridor": "North-South Industrial Corridor",
        "primary_logistics_mode": "Heavy Flatbed Road Freight & Rail Cargo",
        "downstream_buyer_network": "PPADB Civil Infrastructure Tenders, Commercial Property Developers",
        "bottleneck_risk": "HIGH"
    },
    "Mining Supplies & Equipment": {
        "upstream_source_country": "South Africa / Sweden / USA / Australia",
        "primary_origin_hub": "Johannesburg Industrial Hub & Durban Port",
        "border_chokepoint": "Tlokweng / Martin's Drift Border Post",
        "transit_corridor": "Limpopo Trade Corridor",
        "primary_logistics_mode": "Heavy Oversize Road Haulage",
        "downstream_buyer_network": "Debswana (Jwaneng/Orapa), Lucara Diamond, Khoemacau Copper",
        "bottleneck_risk": "CRITICAL"
    },
    "Solar & Energy Systems": {
        "upstream_source_country": "China (Shenzhen) / Germany",
        "primary_origin_hub": "Durban Port (SA) & Walvis Bay Port (Namibia)",
        "border_chokepoint": "Tlokweng / Mamuno One-Stop Border Post",
        "transit_corridor": "Trans-Kalahari Logistics Corridor",
        "primary_logistics_mode": "Containerized Container Trucking",
        "downstream_buyer_network": "Botswana Power Corp (BPC) Microgrids, Off-Grid SMEs, Commercial Farms",
        "bottleneck_risk": "MEDIUM"
    },
    "Agricultural Supplies": {
        "upstream_source_country": "South Africa / Zambia",
        "primary_origin_hub": "Free State Grain Silos (SA) & Lusaka Agricultural Hub (Zambia)",
        "border_chokepoint": "Kazungula Bridge OSBP / Ramatlabama",
        "transit_corridor": "Zambezi & Trans-Kalahari Corridors",
        "primary_logistics_mode": "Bulk Grain & Fertilizer Trucking",
        "downstream_buyer_network": "Pandamatenga Commercial Farms, BMC Livestock Feeders, Local Mills",
        "bottleneck_risk": "HIGH"
    },
    "Educational Services": {
        "upstream_source_country": "South Africa / UK",
        "primary_origin_hub": "Johannesburg Publishing & Educational Distros",
        "border_chokepoint": "Tlokweng",
        "transit_corridor": "Gaborone-Gauteng Corridor",
        "primary_logistics_mode": "Standard Express Freight",
        "downstream_buyer_network": "Ministry of Education, Private Schools, University of Botswana",
        "bottleneck_risk": "LOW"
    }
}

DEFAULT_MAPPING = {
    "upstream_source_country": "South Africa",
    "primary_origin_hub": "Gauteng Industrial Hub (SA)",
    "border_chokepoint": "Tlokweng / Kopfontein OSBP",
    "transit_corridor": "North-South Trade Corridor",
    "primary_logistics_mode": "Inter-State Road Freight",
    "downstream_buyer_network": "Domestic Botswana SME & Retail Consumers",
    "bottleneck_risk": "MEDIUM"
}

class BotswanaSupplyChainGraphEngine:
    def __init__(self):
        self.companies: List[Dict[str, Any]] = []
        if os.path.exists(CSV_INPUT_PATH):
            with open(CSV_INPUT_PATH, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("company_name"):
                        self.companies.append(row)

    def map_supply_chains(self) -> Dict[str, Any]:
        pass

    def run(self):
        print(f"=== BOTSWANA MASTER SUPPLY CHAIN & TRADE GRAPH ENGINE ===")
        print(f"-> Ingesting Company Master Register ({len(self.companies)} companies)...")

        graph_nodes = []
        graph_edges = []
        csv_records = []

        for c in self.companies:
            name = c.get("company_name", "").strip()
            cat = c.get("category", "General Trade").strip()
            phone = c.get("phone", "N/A")
            address = c.get("address", "Botswana")
            url = c.get("source_url", "")

            # Match sector mapping
            mapping = SECTOR_SUPPLY_CHAIN_MAPPING.get(cat, DEFAULT_MAPPING)

            record = {
                "company_name": name,
                "category": cat,
                "phone": phone,
                "address": address,
                "upstream_source_country": mapping["upstream_source_country"],
                "primary_origin_hub": mapping["primary_origin_hub"],
                "border_chokepoint": mapping["border_chokepoint"],
                "transit_corridor": mapping["transit_corridor"],
                "primary_logistics_mode": mapping["primary_logistics_mode"],
                "downstream_buyer_network": mapping["downstream_buyer_network"],
                "bottleneck_risk": mapping["bottleneck_risk"],
                "source_url": url
            }
            csv_records.append(record)

            # Node creation for Graph JSON
            company_node_id = f"BW-COMP-{hash(name) % 100000}"
            origin_node_id = f"HUB-{hash(mapping['primary_origin_hub']) % 100000}"
            border_node_id = f"BRD-{hash(mapping['border_chokepoint']) % 100000}"
            buyer_node_id = f"BUYER-{hash(mapping['downstream_buyer_network']) % 100000}"

            graph_nodes.extend([
                {"id": company_node_id, "label": name, "type": "DOMESTIC_COMPANY", "category": cat},
                {"id": origin_node_id, "label": mapping['primary_origin_hub'], "type": "UPSTREAM_ORIGIN_HUB", "country": mapping['upstream_source_country']},
                {"id": border_node_id, "label": mapping['border_chokepoint'], "type": "BORDER_CHOKEPOINT", "corridor": mapping['transit_corridor']},
                {"id": buyer_node_id, "label": mapping['downstream_buyer_network'], "type": "DOWNSTREAM_BUYER_NETWORK"}
            ])

            graph_edges.extend([
                {"source": origin_node_id, "target": border_node_id, "relationship": "TRANSIT_VIA", "mode": mapping['primary_logistics_mode']},
                {"source": border_node_id, "target": company_node_id, "relationship": "CLEARANCE_TO", "risk": mapping['bottleneck_risk']},
                {"source": company_node_id, "target": buyer_node_id, "relationship": "SUPPLIES_TO"}
            ])

        # Write Master Supply Chain CSV
        fieldnames = [
            "company_name", "category", "phone", "address",
            "upstream_source_country", "primary_origin_hub", "border_chokepoint",
            "transit_corridor", "primary_logistics_mode", "downstream_buyer_network",
            "bottleneck_risk", "source_url"
        ]
        with open(CSV_OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in csv_records:
                writer.writerow(r)

        # Write Graph JSON
        graph_data = {
            "graph_metadata": {
                "country": "Botswana",
                "total_companies_mapped": len(csv_records),
                "total_nodes": len(graph_nodes),
                "total_edges": len(graph_edges)
            },
            "nodes": graph_nodes,
            "edges": graph_edges
        }
        with open(JSON_OUTPUT_PATH, "w", encoding="utf-8") as f:
            json.dump(graph_data, f, indent=2)

        print(f"-> Mapped Supply Chains for {len(csv_records)} Companies.")
        print(f"[CSV SAVED] {CSV_OUTPUT_PATH}")
        print(f"[JSON GRAPH SAVED] {JSON_OUTPUT_PATH}")

if __name__ == "__main__":
    engine = BotswanaSupplyChainGraphEngine()
    engine.run()
