"""
Botswana Business Intelligence API - Institutional Schema Definition
Engineered for High-Frequency Sovereign & Counterparty Risk Intelligence Data Monetization.
Includes Logistics Chokepoints, Contagion Risk, FX Strain, and Natural Language Query Schemas.
"""

from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class ContractStatus(str, Enum):
    AWARDED = "AWARDED"
    ACTIVE = "ACTIVE"
    DISPUTED = "DISPUTED"
    LITIGATED = "LITIGATED"
    DEFAULTED = "DEFAULTED"
    COMPLETED = "COMPLETED"

class CapitalFlowType(str, Enum):
    DIRECT_GRANT = "DIRECT_GRANT"
    LOAN_DISBURSEMENT = "LOAN_DISBURSEMENT"
    PROCUREMENT_PAYMENT = "PROCUREMENT_PAYMENT"
    EQUITY_INJECTION = "EQUITY_INJECTION"
    OFFSHORE_TRANSFER = "OFFSHORE_TRANSFER"

class GazetteSignalType(str, Enum):
    LIQUIDATION_NOTICE = "LIQUIDATION_NOTICE"
    TENDER_AWARD = "TENDER_AWARD"
    COMPANY_DEREGISTRATION = "COMPANY_DEREGISTRATION"
    MORTGAGE_BOND_REGISTER = "MORTGAGE_BOND_REGISTER"

class InvoicingCurrency(str, Enum):
    BWP = "BWP"
    ZAR = "ZAR"
    USD = "USD"
    EUR = "EUR"

# -------------------------------------------------------------------
# 1. Sovereign Parastatal Exposure Schema
# -------------------------------------------------------------------
class ParastatalMetrics(BaseModel):
    total_disbursed_bwp: float = Field(..., description="Total cumulative capital disbursed in BWP")
    total_recovered_bwp: float = Field(..., description="Total capital recovered via auction/repayment")
    recovery_rate_pct: float = Field(..., description="Calculated recovery rate percentage")
    npl_ratio_pct: float = Field(..., description="Non-performing loan / impaired asset ratio")
    mass_write_off_bwp: float = Field(..., description="Recent cumulative asset write-offs")
    litigation_rate_pct: float = Field(..., description="Percentage of funded entities in court")
    risk_score: float = Field(..., ge=0.0, le=10.0, description="Composite Sovereign Risk Score (0-10)")

class SovereignParastatal(BaseModel):
    entity_id: str = Field(..., example="BW-PAR-CEDA")
    name: str = Field(..., example="Citizen Entrepreneurial Development Agency")
    acronym: str = Field(..., example="CEDA")
    jurisdiction: str = Field(default="BW")
    operational_role: str
    metrics: ParastatalMetrics
    spof_dependency: str = Field(..., description="Single Point of Failure vulnerability")
    extraction_vector: str = Field(..., description="Primary systemic leakage mechanism")
    world_bank_verdict: str
    target_scraping_queries: List[str]

# -------------------------------------------------------------------
# 2. Private Vendor & Contractor Schema
# -------------------------------------------------------------------
class DirectorProfile(BaseModel):
    full_name: str
    cipa_director_id: Optional[str] = None
    pep_flag: bool = Field(default=False, description="Politically Exposed Person flag")
    other_directorships: List[str] = []

class VendorContractSummary(BaseModel):
    contract_id: str
    issuing_entity_id: str
    value_bwp: float
    award_date: str
    status: ContractStatus

class VendorEntity(BaseModel):
    vendor_id: str = Field(..., example="BW-VEN-08142")
    cipa_registration_no: str = Field(..., example="BW00001298451")
    company_name: str
    trading_name: Optional[str] = None
    industry_category: str
    directors: List[DirectorProfile]
    total_state_capital_captured_bwp: float
    active_contracts: List[VendorContractSummary]
    risk_level: RiskLevel
    risk_flags: List[str]

# -------------------------------------------------------------------
# 3. Gazette Legal Signals Schema
# -------------------------------------------------------------------
class GazetteSignal(BaseModel):
    signal_id: str
    signal_type: GazetteSignalType
    gazette_reference: str
    matched_text: str
    entities_extracted: List[str]
    line_number: int
    context_snippet: str
    timestamp: str = "2026-08-16T00:00:00Z"

# -------------------------------------------------------------------
# 4. Multi-Source Entity Triangulation Schema
# -------------------------------------------------------------------
class TriangulatedMatch(BaseModel):
    source_database: str
    matched_name: str
    similarity_score: float
    levenshtein_distance: int
    raw_record: Dict[str, Any]

class EntityTriangulationResult(BaseModel):
    query_name: str
    cleaned_query: str
    match_count: int
    top_match: Optional[TriangulatedMatch] = None
    all_matches: List[TriangulatedMatch] = []

# -------------------------------------------------------------------
# 5. Logistics & Border Chokepoint Schema (Layer 1)
# -------------------------------------------------------------------
class BorderChokepoint(BaseModel):
    border_id: str = Field(..., example="BW-BRD-KAZUNGULA")
    port_name: str = Field(..., example="Kazungula Bridge One-Stop Border Post")
    primary_corridor: str = Field(..., example="North-South SADC Transit Corridor")
    daily_truck_volume: int = 450
    avg_customs_clearance_hours: float = 18.5
    operational_status: str = Field(default="OPERATIONAL", example="OPERATIONAL / CONGESTED / CLOSED")
    risk_rating: RiskLevel = RiskLevel.MEDIUM

class LogisticsRoute(BaseModel):
    route_id: str
    origin_hub: str = Field(..., example="Durban Port, South Africa")
    destination_hub: str = Field(..., example="Gaborone Industrial Site, Botswana")
    primary_border_chokepoint: BorderChokepoint
    transit_dependency_score: float = Field(..., ge=0.0, le=1.0, description="1.0 = Total Single Route Dependency")
    alternative_route_available: bool = True
    vulnerable_sectors: List[str] = Field(default=["RETAIL", "CONSTRUCTION", "MINING", "PHARMA"])

# -------------------------------------------------------------------
# 6. Cascading Failure & Contagion Risk Schema (Layer 2)
# -------------------------------------------------------------------
class DownstreamDependency(BaseModel):
    subcontractor_id: str
    subcontractor_name: str
    dependency_type: str = Field(..., example="SOLE_EQUIPMENT_SUPPLIER, HAULAGE_CONTRACTOR")
    exposure_amount_bwp: float

class ContagionRiskMetrics(BaseModel):
    entity_id: str
    entity_name: str
    systemic_importance_index: float = Field(..., ge=0.0, le=10.0, description="Systemic risk if entity fails")
    cascade_depth: int = Field(..., ge=1, description="Number of supply chain tiers deep a collapse ripples")
    vulnerability_vectors: List[str] = Field(..., example=["single_source_supplier", "high_fx_exposure", "state_payment_delay"])
    downstream_subcontractors: List[DownstreamDependency]
    contagion_risk_level: RiskLevel

# -------------------------------------------------------------------
# 7. FX & Currency Exposure Strain Schema (Layer 3)
# -------------------------------------------------------------------
class CurrencyExposureProfile(BaseModel):
    entity_id: str
    entity_name: str
    invoicing_currency: InvoicingCurrency = InvoicingCurrency.ZAR
    revenue_currency: InvoicingCurrency = InvoicingCurrency.BWP
    fx_exposure_ratio: float = Field(..., ge=0.0, le=1.0, description="Ratio of expenses in foreign currency")
    hedging_status_proxy: str = Field(..., example="UNHEDGED_EXPOSED, PARTIALLY_HEDGED, FULLY_HEDGED")
    margin_compression_risk: RiskLevel = RiskLevel.HIGH
    pula_depreciation_impact_pct: float = Field(..., description="Estimated margin drop per 5% ZAR strengthening")

# -------------------------------------------------------------------
# 8. Master Institutional Intelligence Package Schema
# -------------------------------------------------------------------
class InstitutionalIntelligencePackage(BaseModel):
    package_id: str
    timestamp: str
    version: str = "2026.2"
    target_parastatals: List[SovereignParastatal]
    top_vendors: List[VendorEntity]
    recent_gazette_signals: List[GazetteSignal]
    logistics_chokepoints: List[LogisticsRoute]
    contagion_risk_profiles: List[ContagionRiskMetrics]
    macro_fx_exposure_profiles: List[CurrencyExposureProfile]
