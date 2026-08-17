"""
Spider: yc_energy
Target: YC Public API (yc-oss.github.io) — Energy, Climate, Nuclear, Hard Tech tags

Hunts for:
- Nuclear (fission, fusion, robotics, waste)
- Grid-scale (transmission, storage, optimization)
- Clean tech (solar, wind, hydrogen, carbon capture)
- Hard tech (semiconductors, materials, robotics)
- AI + Energy intersection (data center power, load balancing)

No AI filters. No healthcare keywords. Pure energy reconnaissance.
"""
import json
import scrapy
from hardpoint_recon.items import StartupItem


class YCEnergySpider(scrapy.Spider):
    name = "yc_energy"
    allowed_domains = ["yc-oss.github.io"]

    # Energy-relevant YC tags
    target_tags = [
        # Nuclear & advanced energy
        "nuclear",                  # Direct nuclear startups
        "fusion-energy",            # Fusion
        "small-modular-reactors",   # SMRs
        "alternative-battery-tech", # Next-gen batteries
        "energy-storage",           # Grid storage
        "hydrogen-energy",          # H2 economy

        # Grid & infrastructure
        "energy",                   # General energy
        "climate",                  # Climate tech
        "climatetech",              # Climate tech (alt spelling)
        "clean-tech",               # Clean technology
        "renewable-energy",         # Renewables
        "solar-power",              # Solar
        "electric-vehicles",        # EVs (grid load)
        "charging",                 # EV infrastructure
        "smart-grid",               # Grid optimization
        "grid-optimization",        # Grid software

        # Hard tech & robotics
        "hard-tech",                # Physical hardware
        "hardware",                 # Hardware
        "robotics",                 # Robotics (nuclear decommissioning, etc.)
        "advanced-materials",       # Materials science
        "semiconductors",           # Power electronics
        "iot",                      # Sensor networks

        # Carbon & environment
        "carbon-capture-and-removal",  # CCUS
        "sustainability",           # Sustainable systems
        "alternative-fuels",        # Biofuels, e-fuels

        # AI + Energy intersection
        "cloud-computing",          # Data center power
        "data-engineering",         # Grid data
        "automation",               # Plant automation
    ]

    # Batches to prioritize
    target_batches = [
        "W26", "S25", "W25", "F24", "S24", "W24",
        "S23", "W23", "S22", "W22", "S21", "W21",
        "S20", "W20", "S19", "W19",  # Energy takes longer — include older batches
    ]

    custom_settings = {
        "DOWNLOAD_DELAY": 0.5,
        "CONCURRENT_REQUESTS": 16,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 8,
        "RETRY_TIMES": 3,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 0.5,
        "AUTOTHROTTLE_MAX_DELAY": 3,
        "ITEM_PIPELINES": {
            "hardpoint_recon.pipelines.DuplicateFilterPipeline": 100,
            "hardpoint_recon.energy_scorer.EnergyIntelligencePipeline": 200,
            "hardpoint_recon.pipelines.EnergyOutputPipeline": 300,
        },
        "FEEDS": {
            "output/energy_targets_%(time)s.json": {
                "format": "json",
                "encoding": "utf8",
                "store_empty": False,
                "indent": 2,
            },
        },
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.seen_slugs = set()
        base_url = "https://yc-oss.github.io/api/tags/{}.json"
        self.start_urls = [base_url.format(tag) for tag in self.target_tags]

    def parse(self, response):
        tag = response.url.split("/")[-1].replace(".json", "")
        try:
            companies = json.loads(response.body)
        except json.JSONDecodeError as e:
            self.logger.error(f"[Energy] Failed to parse JSON for tag '{tag}': {e}")
            return

        if not isinstance(companies, list):
            self.logger.warning(f"[Energy] Unexpected JSON structure for tag '{tag}'")
            return

        self.logger.info(f"[Energy] Tag '{tag}': {len(companies)} companies")

        for company in companies:
            slug = company.get("slug", "")
            if slug in self.seen_slugs:
                continue
            self.seen_slugs.add(slug)

            item = self._build_item(company, tag, response)
            if item:
                yield item

    def _build_item(self, company, source_tag, response):
        item = StartupItem()
        slug = company.get("slug", "")
        name = company.get("name", "")
        website = company.get("website", "")

        item["name"] = name
        item["url"] = f"https://www.ycombinator.com/companies/{slug}" if slug else ""
        item["domain"] = self._extract_domain(website)
        item["region"] = "na"
        item["source"] = "yc-energy"
        item["source_url"] = response.url

        one_liner = company.get("one_liner", "") or ""
        long_desc = company.get("long_description", "") or ""
        item["description"] = f"{one_liner} {long_desc}".strip()
        item["tagline"] = one_liner

        industries = company.get("industries", []) or []
        tags = company.get("tags", []) or []
        all_tags = list(dict.fromkeys(industries + tags))
        item["industry"] = ", ".join(all_tags)

        item["stage"] = company.get("batch", "")
        item["founded"] = ""
        item["team_size"] = str(company.get("team_size", "")) if company.get("team_size") else ""
        item["website"] = website
        item["linkedin"] = ""
        item["twitter"] = ""
        item["email"] = ""
        item["founders"] = []

        location = company.get("location", "") or ""
        regions = company.get("regions", []) or []
        if location or regions:
            item["region"] = self._infer_region(location, regions)

        # Energy-specific fields
        item["energy_threat_score"] = 0
        item["energy_signals"] = []
        item["energy_category"] = ""

        return item

    def _extract_domain(self, url):
        if not url:
            return ""
        url = url.replace("https://", "").replace("http://", "").replace("www.", "")
        return url.split("/")[0].split("?")[0].lower()

    def _infer_region(self, location, regions):
        text = f"{location} {' '.join(regions)}".lower()
        eu_markers = ["london", "uk", "germany", "france", "netherlands", "spain", "italy", "sweden", "europe"]
        for m in eu_markers:
            if m in text:
                return "eu"
        apac_markers = ["singapore", "india", "japan", "australia", "china"]
        for m in apac_markers:
            if m in text:
                return "apac"
        return "na"

    def handle_error(self, failure):
        self.logger.error(f"[Energy] Request failed: {failure.request.url}")
