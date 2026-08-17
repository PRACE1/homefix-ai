"""
Botswana Sovereign Business Intelligence API Server (FastAPI)
Serves institutional-grade risk schemas, supply chain graphs, and parastatal dossiers.
"""

import os
import json
from typing import List
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from schema import (
    InstitutionalIntelligencePackage,
    SovereignParastatal,
    ParastatalMetrics,
    VendorEntity,
    DirectorProfile,
    VendorContractSummary,
    SupplyChainGraph,
    SupplyChainNode,
    CapitalFlowEdge,
    RiskLevel,
    ContractStatus,
    CapitalFlowType
)

app = FastAPI(
    title="Botswana Sovereign Intelligence API",
    description="Institutional B2B API providing automated risk schemas, parastatal exposure data, and supply chain leakage graphs.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock / Pre-loaded Institutional Database
MOCK_PARASTATALS = [
    SovereignParastatal(
        entity_id="BW-PAR-CEDA",
        name="Citizen Entrepreneurial Development Agency",
        acronym="CEDA",
        jurisdiction="BW",
        operational_role="State-Owned Micro & SME Capital Disbursement Conduit",
        metrics=ParastatalMetrics(
            total_disbursed_bwp=47700000000.0,
            total_recovered_bwp=44100000.0,
            recovery_rate_pct=0.09,
            npl_ratio_pct=72.4,
            mass_write_off_bwp=511000000.0,
            litigation_rate_pct=24.1,
            risk_score=9.8
        ),
        spof_dependency="Ministry of Finance Direct Budget Allocation",
        extraction_vector="Vendor-side capital capture (Equipment importers, consultancy firms, commercial landlords)",
        world_bank_verdict="Recommends ending direct state lending to MSMEs",
        target_scraping_queries=[
            "ceda AND ('tender award' OR 'disbursement' OR 'litigation')",
            "ceda loan default court auction gaborone"
        ]
    ),
    SovereignParastatal(
        entity_id="BW-PAR-BDC",
        name="Botswana Development Corporation",
        acronym="BDC",
        jurisdiction="BW",
        operational_role="State Industrial & Equity Investment Vehicle",
        metrics=ParastatalMetrics(
            total_disbursed_bwp=5200000000.0,
            total_recovered_bwp=850000000.0,
            recovery_rate_pct=16.3,
            npl_ratio_pct=45.0,
            mass_write_off_bwp=350000000.0,
            litigation_rate_pct=18.5,
            risk_score=8.4
        ),
        spof_dependency="Diamond Revenue Windfall Transfers",
        extraction_vector="Offshore joint-venture equity capital leakage & failed greenfield industrial projects",
        world_bank_verdict="Advises divestment from non-performing commercial assets",
        target_scraping_queries=[
            "bdc joint venture liquidation botswana",
            "botswana development corporation equity impairment"
        ]
    ),
    SovereignParastatal(
        entity_id="BW-PAR-BPOPF",
        name="Botswana Public Officers Pension Fund",
        acronym="BPOPF",
        jurisdiction="BW",
        operational_role="Sovereign Asset & Pension Capital Custodian (60% GDP)",
        metrics=ParastatalMetrics(
            total_disbursed_bwp=90000000000.0,
            total_recovered_bwp=0.0,
            recovery_rate_pct=0.0,
            npl_ratio_pct=15.2,
            mass_write_off_bwp=200000000.0,
            litigation_rate_pct=12.0,
            risk_score=6.2
        ),
        spof_dependency="Foreign Asset Manager Mandate Dependency",
        extraction_vector="60%+ capital export to South African / International Asset Managers; management fee leakage",
        world_bank_verdict="Demands strict domestic capital deployment enforcement",
        target_scraping_queries=[
            "bpopf asset allocation south africa mandate",
            "bpopf property portfolio impairment"
        ]
    ),
    SovereignParastatal(
        entity_id="BW-PAR-CMS",
        name="Central Medical Stores",
        acronym="CMS",
        jurisdiction="BW",
        operational_role="National Healthcare Procurement & Distribution Monopoly",
        metrics=ParastatalMetrics(
            total_disbursed_bwp=1800000000.0,
            total_recovered_bwp=0.0,
            recovery_rate_pct=0.0,
            npl_ratio_pct=28.0,
            mass_write_off_bwp=150000000.0,
            litigation_rate_pct=31.2,
            risk_score=9.1
        ),
        spof_dependency="Single-warehouse distribution in Gaborone + SA Distributor Import Dependence",
        extraction_vector="Middleman markup via SA pharmaceutical distributors and sole-source emergency procurement",
        world_bank_verdict="Flags supply chain opacity and sole-source procurement risks",
        target_scraping_queries=[
            "central medical stores tender dispute gaborone",
            "botswana ministry of health drug stockout emergency tender"
        ]
    ),
    SovereignParastatal(
        entity_id="BW-PAR-BITC",
        name="Botswana Investment and Trade Centre",
        acronym="BITC",
        jurisdiction="BW",
        operational_role="Foreign Direct Investment Promotion & Tax Concession Gatekeeper",
        metrics=ParastatalMetrics(
            total_disbursed_bwp=450000000.0,
            total_recovered_bwp=0.0,
            recovery_rate_pct=0.0,
            npl_ratio_pct=82.0,
            mass_write_off_bwp=0.0,
            litigation_rate_pct=5.4,
            risk_score=7.1
        ),
        spof_dependency="Special Economic Zone (SEZ) Infrastructure Delays",
        extraction_vector="Tax-break arbitrage: foreign firms extract concessions, deplete local subsidies, and exit post-expiry",
        world_bank_verdict="Critical of tax-holiday distortions with low local employment transfer",
        target_scraping_queries=[
            "bitc fdi pledge non completion botswana",
            "sez tax holiday exit botswana"
        ]
    )
]

@app.get("/")
def root():
    return {
        "status": "ONLINE",
        "service": "Botswana Sovereign Intelligence Engine",
        "version": "2026.1",
        "endpoints": ["/api/v1/parastatals", "/api/v1/parastatals/{acronym}", "/api/v1/package"]
    }

@app.get("/api/v1/parastatals", response_model=List[SovereignParastatal])
def get_parastatals(min_risk_score: Optional[float] = Query(0.0, ge=0.0, le=10.0)):
    return [p for p in MOCK_PARASTATALS if p.metrics.risk_score >= min_risk_score]

@app.get("/api/v1/parastatals/{acronym}", response_model=SovereignParastatal)
def get_parastatal_by_acronym(acronym: str):
    acronym_clean = acronym.upper()
    for p in MOCK_PARASTATALS:
        if p.acronym == acronym_clean:
            return p
    raise HTTPException(status_code=404, detail=f"Parastatal {acronym_clean} not found in intelligence database.")

@app.get("/api/v1/package", response_model=InstitutionalIntelligencePackage)
def get_full_institutional_package():
    nodes = [
        SupplyChainNode(node_id="BW-PAR-CEDA", node_name="CEDA", node_type="PARASTATAL"),
        SupplyChainNode(node_id="BW-VEN-001", node_name="Apex Equipment Imports (Pty) Ltd", node_type="VENDOR"),
        SupplyChainNode(node_id="ZA-DIST-99", node_name="Gauteng Heavy Machinery Corp", node_type="OFFSHORE_ENTITY"),
    ]
    edges = [
        CapitalFlowEdge(
            source_node_id="BW-PAR-CEDA",
            target_node_id="BW-VEN-001",
            flow_type=CapitalFlowType.LOAN_DISBURSEMENT,
            amount_bwp=14500000.0,
            timestamp="2024-03-15",
            documentation_ref="CEDA Disbursed Grant Ref #8841-BW"
        ),
        CapitalFlowEdge(
            source_node_id="BW-VEN-001",
            target_node_id="ZA-DIST-99",
            flow_type=CapitalFlowType.OFFSHORE_TRANSFER,
            amount_bwp=12800000.0,
            timestamp="2024-03-18",
            documentation_ref="BURS Customs Entry #ZA-BW-9941"
        )
    ]
    graph = SupplyChainGraph(
        graph_id="BW-GRAPH-2026-01",
        nodes=nodes,
        edges=edges,
        total_exposure_bwp=27300000.0
    )
    
    vendor = VendorEntity(
        vendor_id="BW-VEN-001",
        cipa_registration_no="BW000099412A",
        company_name="Apex Equipment Imports (Pty) Ltd",
        industry_category="Heavy Machinery & Fleet Supply",
        directors=[DirectorProfile(full_name="Mpho Kgosi", pep_flag=True)],
        total_state_capital_captured_bwp=14500000.0,
        active_contracts=[
            VendorContractSummary(
                contract_id="PPADB-CEDA-2024-01",
                issuing_entity_id="BW-PAR-CEDA",
                value_bwp=14500000.0,
                award_date="2024-03-10",
                status=ContractStatus.AWARDED
            )
        ],
        risk_level=RiskLevel.HIGH,
        risk_flags=["PEP_DIRECTOR", "OFFSHORE_CAPITAL_DRAIN", "SOLE_SOURCE_CONTRACT"]
    )
    
    return InstitutionalIntelligencePackage(
        package_id="BW-SOV-PKG-2026-V1",
        timestamp="2026-08-16T00:00:00Z",
        target_parastatals=MOCK_PARASTATALS,
        top_vendors=[vendor],
        global_supply_chain_graph=graph
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
