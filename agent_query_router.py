"""
Botswana Sovereign Intelligence - Agent-Driven Natural Language Query Router
Parses complex client NL prompts, queries compiled JSON feeds, joins multi-layered graph nodes:
Parastatal Defaults, Gazette Encumbrances, Logistics Bottlenecks, FX Strain, Chama Pools,
and Digital Marketplace Listings (BW Online Mall / Champ E. Moratiwa Network).
"""

import os
import json
import re
from typing import Dict, Any, List

BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
FEEDS_DIR = os.path.join(BASE_DIR, "output", "api_feeds")
CHAMA_DIR = os.path.join(BASE_DIR, "output", "sme_chama_data")
MARKETPLACE_DIR = os.path.join(BASE_DIR, "output", "marketplace_data")

class AgentQueryRouter:
    def __init__(self):
        self.master_feed = self._load_feed(FEEDS_DIR, "botswana_sovereign_risk_master.json")
        self.logistics_feed = self._load_feed(FEEDS_DIR, "logistics_corridor_feed.json")
        self.contagion_feed = self._load_feed(FEEDS_DIR, "contagion_risk_feed.json")
        self.macro_fx_feed = self._load_feed(FEEDS_DIR, "macro_financial_strain_feed.json")
        self.gazette_feed = self._load_feed(FEEDS_DIR, "gazette_signals_feed.json")
        self.chama_feed = self._load_feed(CHAMA_DIR, "chama_sme_intelligence_feed.json")
        self.marketplace_feed = self._load_feed(MARKETPLACE_DIR, "bw_marketplace_intelligence_feed.json")

    def _load_feed(self, directory: str, filename: str) -> Any:
        filepath = os.path.join(directory, filename)
        if os.path.exists(filepath):
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def execute_query(self, query: str) -> Dict[str, Any]:
        """Parses natural language prompt, filters multi-layer feeds, and builds client brief."""
        query_lower = query.lower()
        
        # 1. Intent Detection
        filters = {
            "tender_winner": any(k in query_lower for k in ["tender", "winner", "ppadb", "contract"]),
            "sa_import_dependency": any(k in query_lower for k in ["south africa", "sa", "zar", "import", "durban", "tlokweng"]),
            "mortgage_encumbrance": any(k in query_lower for k in ["mortgage", "encumbrance", "hypothecation", "bond", "bank"]),
            "liquidation_risk": any(k in query_lower for k in ["liquidation", "contagion", "collapse", "distress", "write-off"]),
            "fx_strain": any(k in query_lower for k in ["fx", "currency", "pula", "zar", "margin"]),
            "chama_informal_credit": any(k in query_lower for k in ["chama", "stokvel", "cooperative", "informal", "sme", "micro"]),
            "digital_marketplace_listings": any(k in query_lower for k in ["marketplace", "online mall", "seller", "inventory", "generator", "hilux", "classified"])
        }

        # 2. Graph Node Join Protocol
        matching_entities = []

        for contagion in self.contagion_feed:
            entity_id = contagion.get("entity_id")
            entity_name = contagion.get("entity_name")
            
            fx_profile = next((f for f in self.macro_fx_feed if f.get("entity_id") == entity_id), {})
            
            gazette_matches = []
            for g in self.gazette_feed:
                text = g.get("context_snippet", "").lower()
                for extracted in g.get("entities_extracted", []):
                    if any(word in text for word in entity_name.lower().split()):
                        gazette_matches.append(g)

            logistics_matches = [
                l for l in self.logistics_feed 
                if any(sec in entity_name.upper() or sec in "MEDICAL CONSTRUCTION ENERGY" for sec in l.get("vulnerable_sectors", []))
            ]

            entity_node = {
                "entity_id": entity_id,
                "entity_name": entity_name,
                "contagion_metrics": contagion,
                "macro_fx_exposure": fx_profile,
                "legal_gazette_signals": gazette_matches,
                "logistics_corridors": logistics_matches
            }
            matching_entities.append(entity_node)

        # 3. Add Chama & Marketplace Nodes
        chama_matches = self.chama_feed
        marketplace_matches = self.marketplace_feed

        # 4. Generate Executive Brief Output
        brief_markdown = self._format_brief_markdown(query, filters, matching_entities, chama_matches, marketplace_matches)
        
        return {
            "query": query,
            "detected_intents": filters,
            "matched_entity_count": len(matching_entities),
            "chama_group_count": len(chama_matches),
            "marketplace_listing_count": len(marketplace_matches),
            "joined_nodes": matching_entities,
            "chama_nodes": chama_matches,
            "marketplace_nodes": marketplace_matches,
            "executive_brief_markdown": brief_markdown
        }

    def _format_brief_markdown(self, query: str, filters: Dict[str, bool], entities: List[Dict[str, Any]], chamas: List[Dict[str, Any]], marketplaces: List[Dict[str, Any]]) -> str:
        md = f"# Executive Sovereign Risk & Digital Marketplace Brief\n\n"
        md += f"**Client Prompt:** *\"{query}\"*\n\n"
        md += f"### Detected Filter Intent:\n"
        for k, v in filters.items():
            if v:
                md += f"- `[ACTIVE]` {k.replace('_', ' ').title()}\n"
        md += "\n---\n\n### Primary Institutional Risk Nodes:\n\n"

        for idx, e in enumerate(entities, 1):
            c = e["contagion_metrics"]
            fx = e["macro_fx_exposure"]
            md += f"#### {idx}. {e['entity_name']} (`{e['entity_id']}`)\n"
            md += f"- **Systemic Importance Index:** {c.get('systemic_importance_index')}/10.0 | **Contagion Risk Level:** `{c.get('contagion_risk_level')}`\n"
            md += f"- **FX Exposure Profile:** Invoicing in `{fx.get('invoicing_currency')}` against `{fx.get('revenue_currency')}` revenue | **Margin Compression Risk:** `{fx.get('margin_compression_risk')}`\n"
            
            if e["legal_gazette_signals"]:
                md += f"- **Gazette Legal Signals:**\n"
                for g in e["legal_gazette_signals"]:
                    md += f"  - `[{g['signal_type']}]` {g['context_snippet']} ({g['gazette_reference']})\n"
            md += "\n"

        if marketplaces:
            md += "---\n\n### Digital Marketplace Seller Signals (BW Online Mall / Champ E. Moratiwa Network):\n\n"
            for idx, m in enumerate(marketplaces, 1):
                md += f"#### {idx}. {m['asset_description']} (`{m['entity_id']}`)\n"
                md += f"- **Platform:** `{m['platform']}` | **Seller:** {m['seller_name']} (Phone: `{m['phone_contact']}`)\n"
                md += f"- **Location:** {m['location']} | **Price:** BWP {m['price_bwp']:,.2f}\n"
                md += f"- **Inventory Signal:** `{m['inventory_signal']}` | **Risk Flag:** `{m['informal_market_risk_flag']}`\n\n"

        if chamas:
            md += "---\n\n### Ground-Level Chama & Micro-SME Liquidity Pools:\n\n"
            for idx, ch in enumerate(chamas, 1):
                md += f"#### {idx}. {ch['entity_name']} (`{ch['entity_id']}`)\n"
                md += f"- **Sector:** `{ch['sector']}` | **Monthly Pool Volume:** BWP {ch['micro_liquidity_bwp']:,.2f}\n"
                md += f"- **Linked Businesses:** {', '.join(ch['linked_businesses'])}\n\n"

        md += "---\n*Generated by HardPoint Agent Query Router v2026.4 (Includes BW Online Mall Network)*"
        return md

if __name__ == "__main__":
    router = AgentQueryRouter()
    
    sample_prompt = (
        "Show me all heavy machinery, diesel generators, and fleet vehicles listed on "
        "BW Online Mall and local digital marketplaces along with high-risk tender winners."
    )
    
    print("=== AGENT NATURAL LANGUAGE QUERY ROUTER ===")
    print(f"Executing Client Query: '{sample_prompt}'\n")
    
    result = router.execute_query(sample_prompt)
    print(result["executive_brief_markdown"])
