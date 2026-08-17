"""
Botswana Government Gazette & Legal Notice Scraper/Parser Module
Extracts high-priority operational signals (Liquidations, Mergers, Tender Awards, Directorship changes)
directly from official Gazette publications and judicial notices.
"""

import re
import json
import os
from typing import List, Dict, Any

class GazetteSignalExtractor:
    def __init__(self):
        # High-value legal signals in Government Gazettes
        self.signal_patterns = {
            "LIQUIDATION_NOTICE": [
                r"in the matter of the liquidation of\s+([\w\s]+)",
                r"notice of voluntary winding up of\s+([\w\s]+)",
                r"surrender of estate of\s+([\w\s]+)"
            ],
            "TENDER_AWARD": [
                r"award of tender no\.?\s*([\w/-]+)\s+to\s+([\w\s]+)",
                r"contract awarded to\s+([\w\s]+)\s+for\s+amount\s+bwp\s*([\d,]+)"
            ],
            "COMPANY_DEREGISTRATION": [
                r"notice of intention to strike off\s+([\w\s]+)\s+from the register",
                r"deregistration of company\s+([\w\s]+)"
            ],
            "MORTGAGE_BOND_REGISTER": [
                r"hypothecation of property by\s+([\w\s]+)\s+in favour of\s+([\w\s]+)"
            ]
        }

    def parse_gazette_text(self, gazette_text: str, gazette_ref: str = "Gazette Vol LXII") -> List[Dict[str, Any]]:
        """Scans raw text of a Government Gazette and extracts structured legal/financial signals."""
        extracted_signals = []

        lines = gazette_text.split("\n")
        for i, line in enumerate(lines):
            line_clean = line.strip()
            if not line_clean:
                continue

            for signal_type, patterns in self.signal_patterns.items():
                for pattern in patterns:
                    match = re.search(pattern, line_clean, re.IGNORECASE)
                    if match:
                        groups = match.groups()
                        extracted_signals.append({
                            "signal_type": signal_type,
                            "gazette_reference": gazette_ref,
                            "matched_text": match.group(0),
                            "entities_extracted": [g.strip() for g in groups],
                            "line_number": i + 1,
                            "context_snippet": line_clean
                        })

        return extracted_signals

if __name__ == "__main__":
    # Sample Gazette Text snippet mimicking official Botswana Gazette legal notices
    sample_gazette = """
    BOTSWANA GOVERNMENT GAZETTE - OFFICIAL NOTICE NO. 401
    
    In the matter of the liquidation of Pula Construction Logistics (Pty) Ltd.
    Notice is hereby given that the first meeting of creditors will be held at Gaborone High Court.
    
    Notice of intention to strike off Kalahari Freight Systems Ltd from the register under Section 312 of CIPA Act.
    
    Award of tender No. MWO-2024/091 to Apex Medical Suppliers Proprietary Limited for amount BWP 14,500,000.
    
    Hypothecation of property by Bushman Safaris Ltd in favour of First National Bank Botswana.
    """

    extractor = GazetteSignalExtractor()
    signals = extractor.parse_gazette_text(sample_gazette, "Gazette Vol LXII No. 42")

    print("=== GOVERNMENT GAZETTE SIGNAL EXTRACTION ===")
    print(json.dumps(signals, indent=2))
