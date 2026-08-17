"""
HardPoint Recon - Item Pipelines
The HardPoint Lens: NLP scoring engine that ranks startups based on their
need for sovereign, offline, edge-compute architecture.
"""
import re
import csv
import os
from collections import defaultdict
from datetime import datetime
from hardpoint_recon.energy_scorer import EnergyIntelligenceScorer, EnergyIntelligencePipeline

class DuplicateFilterPipeline:
    """
    Drop duplicate startups (by domain or name) across all spider runs.
    """
    def __init__(self):
        self.seen_domains = set()
        self.seen_names = set()

    def process_item(self, item, spider):
        if spider.name == "deep_recon":
            return item
        domain = item.get("domain", "").lower().strip()
        name = item.get("name", "").lower().strip()

        if domain and domain in self.seen_domains:
            spider.logger.debug(f"Duplicate domain dropped: {domain}")
            raise DropItem(f"Duplicate domain: {domain}")
        if name and name in self.seen_names:
            spider.logger.debug(f"Duplicate name dropped: {name}")
            raise DropItem(f"Duplicate name: {name}")

        if domain:
            self.seen_domains.add(domain)
        if name:
            self.seen_names.add(name)

        return item


class HardPointScorePipeline:
    """
    The HardPoint Lens: Analyzes startup descriptions and scores them
    based on their existential need for HardPoint Grid's architecture.

    Scoring Logic:
    - +50 pts: Sovereignty-critical industries (healthcare, legal, defense, etc.)
    - +30 pts: High-compute AI workloads (LLM, CV, Generative AI)
    - +20 pts: Compliance/regulatory pain (GDPR, HIPAA, FERPA, SOC2)
    - +15 pts: Edge/on-premise signals
    - +10 pts: Data-sensitive keywords
    - -40 pts: Generic ChatGPT wrapper penalty
    - Drop: Score < 20 (not a qualified target)
    """

    # Industry signals: high-value for sovereign compute
    SOVEREIGN_INDUSTRIES = {
        "healthcare", "health", "medical", "clinical", "patient", "diagnosis",
        "legal", "law", "attorney", "compliance", "regulatory", "regtech",
        "defense", "military", "govtech", "government", "public sector",
        "fintech", "finance", "banking", "insurance", "payments",
        "telecom", "telecommunications", "5g", "network", "isp",
        "edtech", "education", "student", "campus", "university",
    }

    # High-compute AI signals
    HIGH_COMPUTE = {
        "llm", "large language model", "generative ai", "genai",
        "computer vision", "cv", "vision model", "image recognition",
        "video analysis", "multimodal", "foundation model",
        "training", "fine-tuning", "inference", "model serving",
        "real-time", "low-latency", "edge ai", "federated learning",
    }

    # Compliance pain signals
    COMPLIANCE = {
        "gdpr", "hipaa", "ferpa", "soc2", "iso27001", "ccpa",
        "data residency", "data sovereignty", "data localization",
        "audit", "auditable", "explainable", "transparent ai",
        "privacy-first", "privacy preserving", "confidential",
    }

    # Edge/on-premise signals
    EDGE_SIGNALS = {
        "on-premise", "on-prem", "on-device", "offline", "air-gapped",
        "edge compute", "edge computing", "local inference",
        "private cloud", "hybrid cloud", "sovereign cloud",
        "no internet", "disconnected", "field deployment",
    }

    # Data sensitivity signals
    DATA_SENSITIVE = {
        "pii", "phi", "sensitive data", "proprietary data",
        "classified", "confidential data", "personal data",
        "biometric", "genomic", "health records", "financial data",
    }

    # Wrapper penalty: signals of low-value GPT wrappers
    WRAPPER_SIGNALS = {
        "chatgpt wrapper", "gpt wrapper", "thin wrapper",
        "chatbot for", "ai assistant for", "using openai",
        "powered by chatgpt", "powered by gpt-4", "api wrapper",
    }

    def process_item(self, item, spider):
        if spider.name == "deep_recon":
            return item
            
        text = self._extract_text(item)
        score, breakdown, pain_signals = self._calculate_score(text)

        # Apply wrapper penalty
        wrapper_score, wrapper_signals = self._detect_wrapper(text)
        score += wrapper_score
        pain_signals.extend(wrapper_signals)

        # Cap at 100
        score = max(0, min(100, score))

        item["hardpoint_score"] = score
        item["score_breakdown"] = breakdown
        item["pain_signals"] = pain_signals
        item["scraped_at"] = datetime.utcnow().isoformat()

        spider.logger.info(
            f"[HardPoint] {item.get('name', 'Unknown')}: "
            f"Score={score} | Signals={len(pain_signals)}"
        )

        # Drop low-value targets
        if score < 20:
            spider.logger.info(
                f"[HardPoint] Dropped {item.get('name', 'Unknown')} "
                f"(score {score} < threshold 20)"
            )
            raise DropItem(f"Score {score} below threshold")

        return item

    def _extract_text(self, item):
        """Aggregate all textual fields for analysis."""
        parts = []
        for field in ["description", "tagline", "industry", "name"]:
            val = item.get(field, "")
            if val:
                parts.append(str(val))
        return " ".join(parts).lower()

    def _calculate_score(self, text):
        score = 0
        breakdown = {}
        pain_signals = []

        # 1. Sovereign industries (+50 max)
        industry_hits = [w for w in self.SOVEREIGN_INDUSTRIES if w in text]
        if industry_hits:
            pts = min(50, 25 + len(industry_hits) * 5)
            score += pts
            breakdown["sovereign_industry"] = pts
            pain_signals.extend([f"industry:{w}" for w in industry_hits])

        # 2. High compute (+30 max)
        compute_hits = [w for w in self.HIGH_COMPUTE if w in text]
        if compute_hits:
            pts = min(30, 15 + len(compute_hits) * 3)
            score += pts
            breakdown["high_compute"] = pts
            pain_signals.extend([f"compute:{w}" for w in compute_hits])

        # 3. Compliance pain (+20 max)
        compliance_hits = [w for w in self.COMPLIANCE if w in text]
        if compliance_hits:
            pts = min(20, 10 + len(compliance_hits) * 2)
            score += pts
            breakdown["compliance"] = pts
            pain_signals.extend([f"compliance:{w}" for w in compliance_hits])

        # 4. Edge signals (+15 max)
        edge_hits = [w for w in self.EDGE_SIGNALS if w in text]
        if edge_hits:
            pts = min(15, 10 + len(edge_hits) * 2)
            score += pts
            breakdown["edge_ready"] = pts
            pain_signals.extend([f"edge:{w}" for w in edge_hits])

        # 5. Data sensitivity (+10 max)
        data_hits = [w for w in self.DATA_SENSITIVE if w in text]
        if data_hits:
            pts = min(10, 5 + len(data_hits) * 2)
            score += pts
            breakdown["data_sensitivity"] = pts
            pain_signals.extend([f"data:{w}" for w in data_hits])

        return score, breakdown, pain_signals

    def _detect_wrapper(self, text):
        """Detect and penalize generic GPT wrappers."""
        hits = [w for w in self.WRAPPER_SIGNALS if w in text]
        if hits:
            penalty = -40
            signals = [f"wrapper:{w}" for w in hits]
            return penalty, signals
        return 0, []


class RegionOutputPipeline:
    """
    Routes scored startups into region-specific CSV files
    for direct ingestion into the outreach playbook.
    """

    REGIONS = {
        "na": "targets_na.csv",
        "eu": "targets_eu.csv",
        "apac": "targets_apac.csv",
        "mea": "targets_mea.csv",
        "latam": "targets_latam.csv",
        "global": "targets_global.csv",
    }

    def __init__(self):
        self.files = {}
        self.writers = {}
        self.headers = [
            "name", "url", "domain", "region", "source", "industry",
            "stage", "description", "hardpoint_score", "pain_signals",
            "website", "email", "founders", "scraped_at"
        ]

    def open_spider(self, spider):
        output_dir = "output"
        os.makedirs(output_dir, exist_ok=True)

        for region, filename in self.REGIONS.items():
            path = os.path.join(output_dir, filename)
            f = open(path, "w", newline="", encoding="utf-8")
            self.files[region] = f
            writer = csv.DictWriter(f, fieldnames=self.headers)
            writer.writeheader()
            self.writers[region] = writer

    def close_spider(self, spider):
        for f in self.files.values():
            f.close()
        spider.logger.info("Region output files closed.")

    def process_item(self, item, spider):
        region = item.get("region", "global").lower()
        if region not in self.writers:
            region = "global"

        row = {h: item.get(h, "") for h in self.headers}
        # Convert lists to strings for CSV
        if isinstance(row.get("pain_signals"), list):
            row["pain_signals"] = "; ".join(row["pain_signals"])
        if isinstance(row.get("founders"), list):
            row["founders"] = "; ".join(row["founders"])
        if isinstance(row.get("score_breakdown"), dict):
            row["score_breakdown"] = str(row["score_breakdown"])

        self.writers[region].writerow(row)
        return item


# Need DropItem import at module level for pipelines
from scrapy.exceptions import DropItem

class EnergyOutputPipeline:
    """
    Routes energy-sector startups into dedicated energy CSV files.
    Separate from the standard region-based output.
    """

    ENERGY_REGIONS = {
        "na": "energy_targets_na.csv",
        "eu": "energy_targets_eu.csv",
        "apac": "energy_targets_apac.csv",
        "mea": "energy_targets_mea.csv",
        "latam": "energy_targets_latam.csv",
        "global": "energy_targets_global.csv",
    }

    def __init__(self):
        self.files = {}
        self.writers = {}
        self.headers = [
            "name", "url", "domain", "region", "source", "industry",
            "stage", "description", "energy_threat_score", "energy_category",
            "energy_signals", "hardpoint_score", "website", "founders", "scraped_at"
        ]

    def open_spider(self, spider):
        if spider.name != "yc_energy":
            return  # Only activate for energy spider

        output_dir = "output"
        import os
        os.makedirs(output_dir, exist_ok=True)

        for region, filename in self.ENERGY_REGIONS.items():
            path = os.path.join(output_dir, filename)
            f = open(path, "w", newline="", encoding="utf-8")
            self.files[region] = f
            import csv
            writer = csv.DictWriter(f, fieldnames=self.headers)
            writer.writeheader()
            self.writers[region] = writer

    def close_spider(self, spider):
        if spider.name != "yc_energy":
            return
        for f in self.files.values():
            f.close()
        spider.logger.info("Energy output files closed.")

    def process_item(self, item, spider):
        if spider.name != "yc_energy":
            return item

        region = item.get("region", "global").lower()
        if region not in self.writers:
            region = "global"

        import csv
        row = {h: item.get(h, "") for h in self.headers}
        if isinstance(row.get("energy_signals"), list):
            row["energy_signals"] = "; ".join(row["energy_signals"])
        if isinstance(row.get("founders"), list):
            row["founders"] = "; ".join(row["founders"])
        if isinstance(row.get("score_breakdown"), dict):
            row["score_breakdown"] = str(row["score_breakdown"])

        self.writers[region].writerow(row)
        return item
