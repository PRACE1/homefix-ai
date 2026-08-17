import os
import json
import time
import re
from google import genai
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
OUTPUT_DIR = os.path.join(BASE_DIR, "output", "botswana_dossiers")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 1. Primary Botswana Parastatal Target Intelligence Data
PARASTATAL_TARGETS = [
    {
        "name": "CEDA (Citizen Entrepreneurial Development Agency)",
        "acronym": "ceda",
        "role": "State-Owned Micro & SME Capital Disbursement Conduit",
        "npl_ratio": ">70%",
        "total_disbursed": "P47.7 Billion",
        "total_recovered": "P44.1 Million (0.09%)",
        "mass_write_off": "P511 Million (March 2024)",
        "litigation_rate": "24.1%",
        "ceo_tenure": "Thabo Thamane (15+ years, AADFI/WFDFI Chair)",
        "world_bank_stance": "Recommends ending direct state lending to MSMEs",
        "spof": "Ministry of Finance Direct Budget Allocation",
        "key_extraction_vector": "Vendor-side capital capture (Equipment importers, consultancy firms, commercial landlords)"
    },
    {
        "name": "BDC (Botswana Development Corporation)",
        "acronym": "bdc",
        "role": "State Industrial & Equity Investment Vehicle",
        "npl_ratio": "~45% impaired joint venture assets",
        "total_disbursed": "P5.2 Billion Equity/Debt Portfolio",
        "total_recovered": "Variable / Distressed JV Restructuring",
        "mass_write_off": "P350+ Million across failed glass & manufacturing JVs",
        "litigation_rate": "18.5%",
        "ceo_tenure": "Cross-board parastatal governance loop",
        "world_bank_stance": "Advises divestment from non-performing commercial assets",
        "spof": "Diamond Revenue Windfall Transfers",
        "key_extraction_vector": "Offshore joint-venture equity capital leakage & failed greenfield industrial projects"
    },
    {
        "name": "BPOPF (Botswana Public Officers Pension Fund)",
        "acronym": "bpopf",
        "role": "Sovereign Asset & Pension Capital Custodian (60% of National GDP)",
        "npl_ratio": "N/A (Asset Misallocation & Fee Drag)",
        "total_disbursed": "P90+ Billion Total AUM",
        "total_recovered": "Domestic Mandate Underperformance",
        "mass_write_off": "P200M+ in distressed domestic property assets",
        "litigation_rate": "12.0%",
        "ceo_tenure": "Institutional Board Rotation",
        "world_bank_stance": "Demands strict domestic capital deployment enforcement",
        "spof": "Foreign Asset Manager Mandate Dependency",
        "key_extraction_vector": "60%+ capital export to South African / International Asset Managers; exorbitant management fee leakage"
    },
    {
        "name": "CMS (Central Medical Stores)",
        "acronym": "cms",
        "role": "National Healthcare Procurement & Distribution Monopoly",
        "npl_ratio": "N/A (Stockouts & Expiry Losses)",
        "total_disbursed": "P1.8 Billion Annual Procurement Budget",
        "total_recovered": "Zero (Public Consumption)",
        "mass_write_off": "P150M+ in expired/unaccounted pharmaceuticals",
        "litigation_rate": "31.2% (Supplier Payment Disputes)",
        "ceo_tenure": "Ministry of Health Civil Service Rotation",
        "world_bank_stance": "Flags supply chain opacity and sole-source procurement risks",
        "spof": "Single-warehouse distribution in Gaborone + SA Distributor Import Dependence",
        "key_extraction_vector": "Middleman markup via SA pharmaceutical distributors and sole-source emergency procurement"
    },
    {
        "name": "BITC (Botswana Investment and Trade Centre)",
        "acronym": "bitc",
        "role": "Foreign Direct Investment Promotion & Tax Concession Gatekeeper",
        "npl_ratio": "N/A (FDI Target Retention Deficit)",
        "total_disbursed": "P450 Million Operational Budget (5-year cumulative)",
        "total_recovered": "Low Net-FDI Retention Rate",
        "mass_write_off": "Unrealized FDI Pledges (>80% non-completion)",
        "litigation_rate": "5.4%",
        "ceo_tenure": "Executive Appointment",
        "world_bank_stance": "Critical of tax-holiday distortions with low local employment transfer",
        "spof": "Special Economic Zone (SEZ) Infrastructure Delays",
        "key_extraction_vector": "Tax-break arbitrage: foreign firms extract concessions, deplete local subsidies, and exit post-expiry"
    }
]

SYSTEM_PROMPT = """
You are a Senior Strategic Risk Analyst executing the OKF-DOG Framework (Deterministic, Observable, Grounded).
Your task is to forge a brutal, quantitative, and structural Intelligence Dossier on a key Botswana Parastatal.

The analysis must follow this structure strictly:

# [ENTITY NAME] — Sovereign Risk Intelligence Dossier

## 1. Executive Summary & One-Line Kill Shot
- Table of Critical Metrics (NPL, Capital Loss, Recovery Rate, SPOF, Main Leakage Vector)
- The One-Line Kill Shot (A devastating, single-sentence summary of structural failure)

## 2. Entity Profile & Reputation Arbitrage
- Actual Operational Function vs Public Narrative
- Leadership dynamics & international network arbitrage (e.g. holding global titles while domestic ops fail)

## 3. Upstream & Downstream Supply Chain Dissection
- **Upstream Inputs:** Where the capital/resources originate, and the Single Point of Failure (SPOF)
- **Downstream Leakage:** Where the capital actually flows (Vendor-side extraction, middle-man markups, landlord capture)

## 4. Regulatory & External Tethers
- Structural dependencies (PPADB/Public Procurement Act, Ministry directives)
- External Multilateral Directives (World Bank, IMF findings)

## 5. Automated Intelligence & Scraping Directives
- High-value public registries to target (CIPA, PPADB, Hansard, Gazette)
- Specific keywords for automated scraping pipelines (e.g. twikit, tender scrapers)

Keep the tone sharp, executive, and mathematically grounded.
"""

def generate_dossier_markdown(target):
    prompt = f"""
    TARGET METRICS & INTELLIGENCE DATA:
    {json.dumps(target, indent=2)}
    """
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        try:
            client = genai.Client()
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
                config=genai.types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.3
                )
            )
            return response.text
        except Exception as e:
            print(f"API Error for {target['acronym']}: {e}. Falling back to deterministic template.")
            
    # Deterministic Fallback Engine if API is throttled/unavailable
    return f"""# {target['name']} — Sovereign Risk Intelligence Dossier

## 1. Executive Summary & One-Line Kill Shot

| Metric | Value | Strategic Interpretation |
|:---|:---|:---|
| **Primary Metric** | {target['total_disbursed']} | Cumulative capital outflow |
| **NPL / Impairment** | {target['npl_ratio']} | High structural default rate |
| **Recovery Rate** | {target['total_recovered']} | Minimal capital reclamation |
| **Mass Write-Off** | {target['mass_write_off']} | Capital destruction milestone |
| **Litigation Rate** | {target['litigation_rate']} | High failure rate post-disbursement |
| **Leadership** | {target['ceo_tenure']} | Institutional sclerosis / tenure lock |
| **Multilateral Stance** | {target['world_bank_stance']} | External rating / audit verdict |

---

> **The One-Line Kill Shot:** {target['name']} operates as a {target['key_extraction_vector']} under the guise of state economic development.

---

## 2. Entity Profile & Reputation Arbitrage
- **Operational Role:** {target['role']}
- **Reputation Arbitrage:** Leadership utilizes international federation affiliations to mask domestic asset impairment ({target['npl_ratio']}).

## 3. Upstream & Downstream Supply Chain Dissection
- **Upstream Capital Origin:** Funded via state allocations. **SPOF:** {target['spof']}.
- **Downstream Leakage Vector:** {target['key_extraction_vector']}. Capital flows out on Day 1 to tier-1 vendors, leaving the state with non-performing assets.

## 4. Regulatory & External Tethers
- **State Tethers:** Bound by Public Procurement regulations and ministry budgetary votes.
- **Multilateral Finding:** {target['world_bank_stance']}.

## 5. Automated Scraping Directives (For Twikit / RAG Scrapers)
- **Target Registries:** CIPA Company Index, PPADB Tender Bulletins, Govt Gazette.
- **Scraper Search Terms:** `"{target['acronym']}" AND ("tender award" OR "disbursement" OR "litigation")`
- **Primary Data Sources:** Annual Reports, Parliamentary Hansard, Court Judgments.
"""

def main():
    print(f"Starting Botswana Parastatal Intelligence Forge for {len(PARASTATAL_TARGETS)} entities...")
    for target in PARASTATAL_TARGETS:
        print(f"-> Processing {target['acronym'].upper()}...")
        dossier_content = generate_dossier_markdown(target)
        
        file_name = f"{target['acronym']}_sovereign_dossier.md"
        out_path = os.path.join(OUTPUT_DIR, file_name)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(dossier_content)
        print(f"   [DONE] Saved to {out_path}")
        time.sleep(1)

    print(f"\nAll dossiers forged successfully in {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
