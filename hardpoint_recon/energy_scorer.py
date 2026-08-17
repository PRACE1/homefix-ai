"""
Energy Intelligence Scorer

Analyzes startup descriptions and scores them based on energy-sector
pain signals: regulatory barriers, CapEx intensity, hardware complexity,
grid integration challenges, and AI/energy intersection.

Scoring Logic:
- +60 pts: Nuclear (highest barrier, longest timeline, biggest moat)
- +50 pts: Grid-scale / utility-facing (interconnection queues, regulation)
- +40 pts: Hard tech / robotics (physical manufacturing, supply chains)
- +30 pts: AI + Energy intersection (data center power, load balancing)
- +25 pts: Carbon capture / climate (policy-dependent, emerging market)
- +20 pts: Storage / battery (commoditizing but still capital intensive)
- +15 pts: Clean tech / solar / wind (mature, competitive)
- +10 pts: EV / charging infrastructure (grid impact)
- Drop: Score < 15 (not a deep-tech energy target)
"""
import re
from datetime import datetime


class EnergyIntelligenceScorer:
    """
    Standalone scorer that can be plugged into Scrapy pipeline
    or used independently for batch scoring.
    """

    # Nuclear signals — highest value, highest barrier
    NUCLEAR = {
        "nuclear", "fission", "fusion", "reactor", "radiation", "radioactive",
        "uranium", "plutonium", "tritium", "deuterium", "tokamak",
        "nrc", "nuclear regulatory", "nuclear waste", "spent fuel",
        "nuclear decommissioning", "nuclear robotics", "nuclear inspection",
        "small modular reactor", "smr", "microreactor", "breeder reactor",
        "molten salt reactor", "msr", "fast reactor", "pebble bed",
        "nuclear medicine", "isotope", "nuclear engineering",
    }

    # Grid-scale signals — utility-facing, regulated
    GRID_SCALE = {
        "grid", "transmission", "distribution", "utility", "interconnection",
        "load balancing", "demand response", "peak shaving", "grid optimization",
        "smart grid", "microgrid", "virtual power plant", "vpp",
        "frequency regulation", "ancillary services", "grid stability",
        "power line", "substation", "transformer", "hvac", "inverter",
        "grid-scale storage", "grid integration", "queue", "interconnection queue",
        "ferc", "independent system operator", "iso", "regional transmission",
        "rto", "capacity market", "energy market", "wholesale electricity",
    }

    # Hard tech / robotics — physical, manufactured, supply chain
    HARD_TECH = {
        "hardware", "robotics", "robot", "autonomous", "drone", "uav",
        "sensor", "actuator", "turbine", "compressor", "pump", "valve",
        "manufacturing", "fabrication", " machining", "welding",
        "composite", "alloy", "ceramic", "superalloy", "refractory",
        "supply chain", "bill of materials", "bom", "procurement",
        "capex", "capital expenditure", "heavy industry", "industrial",
        "mechanical", "thermal", "pressure vessel", "containment",
    }

    # AI + Energy intersection — the compute/power bottleneck
    AI_ENERGY = {
        "data center", "datacenter", "compute", "inference", "training",
        "gpu", "accelerator", "ai infrastructure", "ml infrastructure",
        "load forecasting", "predictive maintenance", "digital twin",
        "anomaly detection", "optimization", "reinforcement learning",
        "neural network", "deep learning", "computer vision",
        "ai-powered", "machine learning", "algorithm",
    }

    # Carbon capture / climate — policy-driven, emerging
    CARBON_CLIMATE = {
        "carbon capture", "ccus", "ccs", "direct air capture", "dac",
        "carbon removal", "sequestration", "geologic storage",
        "carbon credit", "carbon offset", "carbon market", "cap and trade",
        "emissions trading", "co2", "greenhouse gas", "ghg",
        "climate tech", "climate adaptation", "resilience",
    }

    # Storage / battery — capital intensive, commoditizing
    STORAGE = {
        "battery", "batteries", "lithium", "solid state", "flow battery",
        "redox", "sodium", "iron-air", "compressed air", "pumped hydro",
        "thermal storage", "molten salt storage", "flywheel",
        "energy storage", "storage system", "battery management", "bms",
        "second life battery", "recycling", "battery recycling",
    }

    # Clean tech / solar / wind — mature, competitive
    CLEAN_TECH = {
        "solar", "photovoltaic", "pv", "concentrated solar", "csp",
        "wind", "turbine", "offshore wind", "onshore wind",
        "hydro", "hydropower", "geothermal", "biomass", "biogas",
        "anaerobic digestion", "waste-to-energy", "wte",
        "hydrogen", "green hydrogen", "electrolyzer", "fuel cell",
        "perovskite", "tandem cell", "bifacial", "floating solar",
    }

    # EV / charging — grid impact, infrastructure
    EV_CHARGING = {
        "electric vehicle", "ev", "ev charging", "fast charging",
        "supercharger", "charging network", "charging station",
        "vehicle-to-grid", "v2g", "bidirectional charging",
        "fleet electrification", "electric bus", "electric truck",
        "battery electric", "bev", "range anxiety",
    }

    # Wrapper / software-only penalty (not a real energy target)
    WRAPPER_PENALTY = {
        "carbon calculator", "carbon tracker", "sustainability dashboard",
        "esg reporting", "esg software", "climate risk", "climate data",
        "carbon accounting", "emissions tracker", "offset marketplace",
        "consulting", "advisory", "marketplace", "broker",
    }

    def score(self, item):
        """
        Score a StartupItem and return enriched item with energy metrics.
        Can be called from Scrapy pipeline or standalone.
        """
        text = self._extract_text(item)
        score, breakdown, signals, category = self._calculate_score(text)

        # Apply wrapper penalty
        wrapper_score, wrapper_signals = self._detect_wrapper(text)
        score += wrapper_score
        signals.extend(wrapper_signals)

        # Cap and floor
        score = max(0, min(100, score))

        item["energy_threat_score"] = score
        item["energy_signals"] = signals
        item["energy_category"] = category
        item["score_breakdown"] = breakdown
        item["scraped_at"] = datetime.utcnow().isoformat()

        return item, score >= 15  # (item, is_qualified)

    def _extract_text(self, item):
        parts = []
        for field in ["description", "tagline", "industry", "name"]:
            val = item.get(field, "")
            if val:
                parts.append(str(val))
        return " ".join(parts).lower()

    def _calculate_score(self, text):
        score = 0
        breakdown = {}
        signals = []
        category = "general"
        max_cat_score = 0

        def update_cat(c, p):
            nonlocal category, max_cat_score
            if p > max_cat_score:
                category = c
                max_cat_score = p

        # 1. Nuclear (+60 max)
        nuclear_hits = [w for w in self.NUCLEAR if w in text]
        if nuclear_hits:
            pts = min(60, 40 + len(nuclear_hits) * 5)
            score += pts
            breakdown["nuclear"] = pts
            signals.extend([f"nuclear:{w}" for w in nuclear_hits])
            update_cat("nuclear", pts)

        # 2. Grid-scale (+50 max)
        grid_hits = [w for w in self.GRID_SCALE if w in text]
        if grid_hits:
            pts = min(50, 30 + len(grid_hits) * 4)
            score += pts
            breakdown["grid_scale"] = pts
            signals.extend([f"grid:{w}" for w in grid_hits])
            update_cat("grid", pts)

        # 3. Hard tech / robotics (+40 max)
        hard_hits = [w for w in self.HARD_TECH if w in text]
        if hard_hits:
            pts = min(40, 25 + len(hard_hits) * 3)
            score += pts
            breakdown["hard_tech"] = pts
            signals.extend([f"hard:{w}" for w in hard_hits])
            update_cat("hard_tech", pts)

        # 4. AI + Energy (+30 max)
        ai_hits = [w for w in self.AI_ENERGY if w in text]
        if ai_hits:
            pts = min(30, 15 + len(ai_hits) * 3)
            score += pts
            breakdown["ai_energy"] = pts
            signals.extend([f"ai:{w}" for w in ai_hits])
            update_cat("ai_energy", pts)

        # 5. Carbon / Climate (+25 max)
        carbon_hits = [w for w in self.CARBON_CLIMATE if w in text]
        if carbon_hits:
            pts = min(25, 15 + len(carbon_hits) * 2)
            score += pts
            breakdown["carbon_climate"] = pts
            signals.extend([f"carbon:{w}" for w in carbon_hits])
            update_cat("carbon", pts)

        # 6. Storage / Battery (+20 max)
        storage_hits = [w for w in self.STORAGE if w in text]
        if storage_hits:
            pts = min(20, 10 + len(storage_hits) * 2)
            score += pts
            breakdown["storage"] = pts
            signals.extend([f"storage:{w}" for w in storage_hits])
            update_cat("storage", pts)

        # 7. Clean tech (+15 max)
        clean_hits = [w for w in self.CLEAN_TECH if w in text]
        if clean_hits:
            pts = min(15, 8 + len(clean_hits) * 2)
            score += pts
            breakdown["clean_tech"] = pts
            signals.extend([f"clean:{w}" for w in clean_hits])
            update_cat("clean_tech", pts)

        # 8. EV / Charging (+10 max)
        ev_hits = [w for w in self.EV_CHARGING if w in text]
        if ev_hits:
            pts = min(10, 5 + len(ev_hits) * 2)
            score += pts
            breakdown["ev_charging"] = pts
            signals.extend([f"ev:{w}" for w in ev_hits])
            update_cat("ev", pts)

        return score, breakdown, signals, category


    def _detect_wrapper(self, text):
        hits = [w for w in self.WRAPPER_PENALTY if w in text]
        if hits:
            penalty = -30
            signals = [f"wrapper:{w}" for w in hits]
            return penalty, signals
        return 0, []


# Scrapy Pipeline wrapper
class EnergyIntelligencePipeline:
    """
    Scrapy Item Pipeline wrapper for EnergyIntelligenceScorer.
    Drop unqualified targets (score < 15).
    """

    def __init__(self):
        self.scorer = EnergyIntelligenceScorer()
        self.processed = 0
        self.dropped = 0

    def process_item(self, item, spider):
        item, qualified = self.scorer.score(item)
        self.processed += 1

        spider.logger.info(
            f"[EnergyScorer] {item.get('name', 'Unknown')}: "
            f"Score={item['energy_threat_score']} | "
            f"Category={item['energy_category']} | "
            f"Signals={len(item['energy_signals'])}"
        )

        if not qualified:
            self.dropped += 1
            spider.logger.info(
                f"[EnergyScorer] Dropped {item.get('name', 'Unknown')} "
                f"(score {item['energy_threat_score']} < threshold 15)"
            )
            from scrapy.exceptions import DropItem
            raise DropItem(f"Energy score {item['energy_threat_score']} below threshold")

        return item

    def close_spider(self, spider):
        spider.logger.info(
            f"[EnergyScorer] Complete: {self.processed} processed, "
            f"{self.dropped} dropped, {self.processed - self.dropped} qualified"
        )
