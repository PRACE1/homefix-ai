"""
Botswana Sovereign Business Intelligence - Data Structuring & Export Engine
Outputs institutional JSON feeds across 6 intelligence layers:
1. Parastatal Exposure
2. Gazette Legal Signals
3. Multi-Source Entity Triangulation
4. Logistics & Border Chokepoints
5. Cascading Contagion Risk
6. Macro FX Strain Exposure
"""

import os
import json
from gazette_ingestion import GazetteSignalExtractor
from fuzzy_triangulation_engine import EntityTriangulator

BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "api_feeds")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 1. Gazette Signals Extraction
SAMPLE_GAZETTE_TEXT = """
BOTSWANA GOVERNMENT GAZETTE - OFFICIAL NOTICE NO. 401

In the matter of the liquidation of Pula Construction Logistics (Pty) Ltd.
Notice is hereby given that the first meeting of creditors will be held at Gaborone High Court.

Notice of intention to strike off Kalahari Freight Systems Ltd from the register under Section 312 of CIPA Act.

Award of tender No. MWO-2024/091 to Apex Medical Suppliers Proprietary Limited for amount BWP 14,500,000.

Hypothecation of property by Bushman Safaris Ltd in favour of First National Bank Botswana.
"""
extractor = GazetteSignalExtractor()
parsed_gazette_signals = extractor.parse_gazette_text(SAMPLE_GAZETTE_TEXT, "Gazette Vol LXII No. 42")

# 2. Triangulation Mock Engine
MOCK_SECONDARY_DBS = {
    "PPADB_TENDERS": [
        {"company_name": "Pula Energy Holdings Proprietary Limited", "tender_id": "PPADB-2024-091", "value_bwp": 45000000},
        {"company_name": "Kalahari Mining Logistics Co", "tender_id": "PPADB-2023-112", "value_bwp": 12000000}
    ],
    "SA_CIPC": [
        {"company_name": "Pula Energy Holdings SA", "cipc_reg": "2019/884129/07", "directors": ["M. Smith", "J. Phiri"]},
        {"company_name": "Kalahari Mining Logistics (Pty) Ltd", "cipc_reg": "2015/091442/07", "directors": ["A. Botha"]}
    ]
}
triangulator = EntityTriangulator(MOCK_SECONDARY_DBS)
sample_triangulation = triangulator.match_entity("Pula Energy Holdngs Pty")

# 3. Dedicated Intelligence Layer Data Sets
LOGISTICS_CORRIDOR_DATA = [
    {
        "route_id": "ROUTE-BW-SA-01",
        "origin_hub": "Durban Port / City Deep, South Africa",
        "destination_hub": "Gaborone Industrial Sites, Botswana",
        "primary_border_chokepoint": {
            "border_id": "BW-BRD-TLOKWENG",
            "port_name": "Tlokweng / Kopfontein Border Post",
            "primary_corridor": "North-South Trade Corridor",
            "daily_truck_volume": 620,
            "avg_customs_clearance_hours": 14.2,
            "operational_status": "CONGESTED",
            "risk_rating": "HIGH"
        },
        "transit_dependency_score": 0.88,
        "alternative_route_available": True,
        "vulnerable_sectors": ["RETAIL", "FAST_MOVING_CONSUMER_GOODS", "CONSTRUCTION"]
    },
    {
        "route_id": "ROUTE-BW-NAM-02",
        "origin_hub": "Walvis Bay Port, Namibia",
        "destination_hub": "Gaborone West Industrial, Botswana",
        "primary_border_chokepoint": {
            "border_id": "BW-BRD-MAMUNO",
            "port_name": "Mamuno One-Stop Border Post",
            "primary_corridor": "Trans-Kalahari Logistics Corridor",
            "daily_truck_volume": 210,
            "avg_customs_clearance_hours": 6.5,
            "operational_status": "OPERATIONAL",
            "risk_rating": "LOW"
        },
        "transit_dependency_score": 0.42,
        "alternative_route_available": True,
        "vulnerable_sectors": ["COPPER_EXPORT", "MINING_EQUIPMENT"]
    },
    {
        "route_id": "ROUTE-BW-ZAM-03",
        "origin_hub": "Copperbelt / Lusaka, Zambia",
        "destination_hub": "Kazungula Bridge Depot, Botswana",
        "primary_border_chokepoint": {
            "border_id": "BW-BRD-KAZUNGULA",
            "port_name": "Kazungula Bridge OSBP",
            "primary_corridor": "Zambezi Trade Corridor",
            "daily_truck_volume": 380,
            "avg_customs_clearance_hours": 9.0,
            "operational_status": "OPERATIONAL",
            "risk_rating": "MEDIUM"
        },
        "transit_dependency_score": 0.75,
        "alternative_route_available": False,
        "vulnerable_sectors": ["FUEL_TRANSIT", "MINERAL_TRANSIT", "AGRICULTURE"]
    }
]

CONTAGION_RISK_DATA = [
    {
        "entity_id": "BW-VEN-001",
        "entity_name": "Apex Medical Suppliers Proprietary Limited",
        "systemic_importance_index": 8.9,
        "cascade_depth": 3,
        "vulnerability_vectors": ["single_source_supplier", "high_fx_exposure", "state_payment_delay"],
        "downstream_subcontractors": [
            {
                "subcontractor_id": "BW-SUB-101",
                "subcontractor_name": "Gaborone Cold Chain Haulage (Pty) Ltd",
                "dependency_type": "SOLE_LOGISTICS_PROVIDER",
                "exposure_amount_bwp": 4200000.0
            },
            {
                "subcontractor_id": "BW-SUB-102",
                "subcontractor_name": "Kalahari Biomedical Diagnostics",
                "dependency_type": "LAB_EQUIPMENT_MAINTAINER",
                "exposure_amount_bwp": 1800000.0
            }
        ],
        "contagion_risk_level": "CRITICAL"
    },
    {
        "entity_id": "BW-VEN-002",
        "entity_name": "Pula Energy Holdings Proprietary Limited",
        "systemic_importance_index": 7.4,
        "cascade_depth": 2,
        "vulnerability_vectors": ["high_leverage", "delayed_tender_milestone"],
        "downstream_subcontractors": [
            {
                "subcontractor_id": "BW-SUB-201",
                "subcontractor_name": "Shashe Civil Engineering Works",
                "dependency_type": "CIVIL_WORKS_CONTRACTOR",
                "exposure_amount_bwp": 12500000.0
            }
        ],
        "contagion_risk_level": "HIGH"
    }
]

MACRO_FX_EXPOSURE_DATA = [
    {
        "entity_id": "BW-VEN-001",
        "entity_name": "Apex Medical Suppliers Proprietary Limited",
        "invoicing_currency": "ZAR",
        "revenue_currency": "BWP",
        "fx_exposure_ratio": 0.85,
        "hedging_status_proxy": "UNHEDGED_EXPOSED",
        "margin_compression_risk": "HIGH",
        "pula_depreciation_impact_pct": 4.8
    },
    {
        "entity_id": "BW-VEN-002",
        "entity_name": "Pula Energy Holdings Proprietary Limited",
        "invoicing_currency": "USD",
        "revenue_currency": "BWP",
        "fx_exposure_ratio": 0.65,
        "hedging_status_proxy": "PARTIALLY_HEDGED",
        "margin_compression_risk": "MEDIUM",
        "pula_depreciation_impact_pct": 3.1
    }
]

MASTER_PACKAGE_DATA = {
    "package_id": "BW-SOV-PKG-2026-V2",
    "timestamp": "2026-08-16T00:00:00Z",
    "version": "2026.2",
    "parastatal_exposure_matrix": [
        {
            "entity_id": "BW-PAR-CEDA",
            "name": "Citizen Entrepreneurial Development Agency",
            "acronym": "CEDA",
            "operational_role": "State-Owned Micro & SME Capital Disbursement Conduit",
            "financial_metrics": {
                "total_disbursed_bwp": 47700000000.0,
                "total_recovered_bwp": 44100000.0,
                "recovery_rate_pct": 0.09,
                "npl_ratio_pct": 72.4,
                "mass_write_off_bwp": 511000000.0,
                "litigation_rate_pct": 24.1,
                "risk_score": 9.8
            },
            "spof_dependency": "Ministry of Finance Direct Budget Allocation",
            "extraction_vector": "Vendor-side capital capture (Equipment importers, consultancy firms, commercial landlords)",
            "world_bank_audit_verdict": "Recommends ending direct state lending to MSMEs",
            "scraper_target_queries": [
                "ceda AND ('tender award' OR 'disbursement' OR 'litigation')",
                "ceda loan default court auction gaborone"
            ]
        },
        {
            "entity_id": "BW-PAR-BDC",
            "name": "Botswana Development Corporation",
            "acronym": "BDC",
            "operational_role": "State Industrial & Equity Investment Vehicle",
            "financial_metrics": {
                "total_disbursed_bwp": 5200000000.0,
                "total_recovered_bwp": 850000000.0,
                "recovery_rate_pct": 16.3,
                "npl_ratio_pct": 45.0,
                "mass_write_off_bwp": 350000000.0,
                "litigation_rate_pct": 18.5,
                "risk_score": 8.4
            },
            "spof_dependency": "Diamond Revenue Windfall Transfers",
            "extraction_vector": "Offshore joint-venture equity capital leakage & failed greenfield industrial projects",
            "world_bank_audit_verdict": "Advises divestment from non-performing commercial assets",
            "scraper_target_queries": [
                "bdc joint venture liquidation botswana",
                "botswana development corporation equity impairment"
            ]
        }
    ],
    "gazette_legal_signals": parsed_gazette_signals,
    "logistics_corridor_chokepoints": LOGISTICS_CORRIDOR_DATA,
    "contagion_risk_profiles": CONTAGION_RISK_DATA,
    "macro_fx_exposure_profiles": MACRO_FX_EXPOSURE_DATA,
    "sample_triangulation_match": sample_triangulation
}

def export_all_feeds():
    feeds = {
        "logistics_corridor_feed.json": LOGISTICS_CORRIDOR_DATA,
        "contagion_risk_feed.json": CONTAGION_RISK_DATA,
        "macro_financial_strain_feed.json": MACRO_FX_EXPOSURE_DATA,
        "gazette_signals_feed.json": parsed_gazette_signals,
        "triangulation_sample_feed.json": sample_triangulation,
        "botswana_sovereign_risk_master.json": MASTER_PACKAGE_DATA
    }
    
    for filename, content in feeds.items():
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(content, f, indent=2)
        print(f"[EXPORTED] {filename} -> {filepath}")

if __name__ == "__main__":
    export_all_feeds()
