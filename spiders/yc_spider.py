"""
Spider: yc_scout v2.0
Target: Y Combinator Public API (yc-oss/api on GitHub)
URL Pattern: https://yc-oss.github.io/api/tags/{tag-slug}.json

This is a complete rewrite. Instead of scraping the Next.js frontend
(which breaks every time YC updates their UI), we hit their public JSON
API endpoints directly. Clean, fast, no bot protection.

Target tags for HardPoint Recon (sovereign compute candidates):
- healthcare (207)
- health-tech (173)
- digital-health (116)
- defense (25)
- govtech (51)
- legaltech (57)
- compliance (72)
- fintech (699)
- edtech (19)
- education (164)
- artificial-intelligence (964)
- generative-ai (251)
- machine-learning (233)
- computer-vision (77)
- cybersecurity (49)
- telecommunications (27)
- edge-computing-semiconductors (4)
"""
import json
import scrapy
from hardpoint_recon.items import StartupItem


class YCScoutSpider(scrapy.Spider):
    name = "yc_scout"
    allowed_domains = ["yc-oss.github.io"]

    # HardPoint-relevant YC tags mapped to estimated company counts
    # These are the tags most likely to contain sovereign-compute-desperate startups
    target_tags = [
        # Healthcare & regulated industries (high sovereignty need)
        "healthcare",           # 207
        "health-tech",          # 173
        "digital-health",       # 116
        "healthcare-it",        # 39
        "medical-devices",      # 67
        "telehealth",           # 30
        "telemedicine",         # 30
        "mental-health-tech",   # 37
        "consumer-health-services",  # 109
        "biotech",              # 144
        "diagnostics",          # 32
        "drug-discovery",       # 33

        # Defense & government (air-gapped, classified)
        "defense",              # 25
        "govtech",              # 51
        "cybersecurity",        # 49
        "security",             # 93
        "devsecops",            # 34
        "compliance",           # 72
        "regtech",              # 20

        # Legal & financial (regulatory pressure)
        "legaltech",            # 57
        "legal",                # 39
        "fintech",              # 699
        "finance",              # 95
        "insurance",            # 78
        "banking-as-a-service", # 27
        "neobank",              # 51
        "payments",             # 146

        # Education (FERPA, student data)
        "edtech",               # 19
        "education",            # 164
        "elearning",            # 52
        "ai-enhanced-learning", # 46

        # Telecom & infrastructure
        "telecommunications",   # 27
        "infrastructure",       # 128
        "cloud-computing",      # 49
        "edge-computing-semiconductors",  # 4
        "iot",                  # 44
        "networks",             # 4

        # High-compute AI (inference cost pain)
        "artificial-intelligence",  # 964
        "ai",                   # 870
        "generative-ai",        # 251
        "machine-learning",     # 233
        "computer-vision",      # 77
        "deep-learning",        # 42
        "nlp",                  # 21
        "robotics",             # 136

        # Data-sensitive / privacy
        "privacy",              # 19
        "biometrics",           # 7
        "identity",             # 16
        "data-engineering",     # 103
    ]

    # Batches to prioritize (recent = more likely to still be building infra)
    target_batches = [
        "W26", "S25", "W25", "F24", "S24", "W24",
        "S23", "W23", "S22", "W22", "S21", "W21",
    ]

    custom_settings = {
        "DOWNLOAD_DELAY": 0.5,      # API is fast and public; be polite but quick
        "CONCURRENT_REQUESTS": 16,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 8,
        "RETRY_TIMES": 3,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 0.5,
        "AUTOTHROTTLE_MAX_DELAY": 3,
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Track seen slugs to deduplicate across tags
        self.seen_slugs = set()

    def start_requests(self):
        """Generate requests for each target tag endpoint."""
        base_url = "https://yc-oss.github.io/api/tags/{}.json"

        for tag in self.target_tags:
            url = base_url.format(tag)
            yield scrapy.Request(
                url,
                callback=self.parse_tag,
                meta={"tag": tag},
                errback=self.handle_error,
            )

    def parse_tag(self, response):
        """Parse a tag JSON endpoint."""
        tag = response.meta["tag"]

        try:
            companies = json.loads(response.body)
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON for tag '{tag}': {e}")
            return

        if not isinstance(companies, list):
            self.logger.warning(f"Unexpected JSON structure for tag '{tag}': not a list")
            return

        self.logger.info(f"Tag '{tag}': {len(companies)} companies found")

        for company in companies:
            slug = company.get("slug", "")

            # Deduplicate across tags
            if slug in self.seen_slugs:
                continue
            self.seen_slugs.add(slug)

            # Batch filter
            batch = company.get("batch", "")
            if batch and batch not in self.target_batches:
                continue

            item = self._build_item(company, tag, response)
            if item:
                yield item

    def _build_item(self, company, source_tag, response):
        """Build a StartupItem from YC API company dict."""
        item = StartupItem()

        slug = company.get("slug", "")
        name = company.get("name", "")
        website = company.get("website", "")

        item["name"] = name
        item["url"] = f"https://www.ycombinator.com/companies/{slug}" if slug else ""
        item["domain"] = self._extract_domain(website)
        item["region"] = "na"  # YC is US-centric; refine via location if needed
        item["source"] = "yc-api"
        item["source_url"] = response.url

        # Build rich description from multiple fields
        one_liner = company.get("one_liner", "") or ""
        long_desc = company.get("long_description", "") or ""
        item["description"] = f"{one_liner} {long_desc}".strip()
        item["tagline"] = one_liner

        # Industry: combine YC's own tags
        industries = company.get("industries", []) or []
        tags = company.get("tags", []) or []
        all_tags = list(dict.fromkeys(industries + tags))  # dedupe preserve order
        item["industry"] = ", ".join(all_tags)

        item["stage"] = company.get("batch", "")
        item["founded"] = ""
        item["team_size"] = str(company.get("team_size", "")) if company.get("team_size") else ""

        item["website"] = website
        item["linkedin"] = ""
        item["twitter"] = ""
        item["email"] = ""
        item["founders"] = []  # YC API doesn't expose founders in the tag endpoints

        # Location-based region refinement
        location = company.get("location", "") or ""
        regions = company.get("regions", []) or []
        if location or regions:
            item["region"] = self._infer_region(location, regions)

        return item

    def _extract_domain(self, url):
        if not url:
            return ""
        url = url.replace("https://", "").replace("http://", "").replace("www.", "")
        return url.split("/")[0].split("?")[0].lower()

    def _infer_region(self, location, regions):
        """Refine region based on YC location data."""
        text = f"{location} {' '.join(regions)}".lower()

        # Europe
        eu_markers = [
            "london", "uk", "united kingdom", "england", "france", "paris",
            "germany", "berlin", "munich", "netherlands", "amsterdam",
            "spain", "madrid", "barcelona", "italy", "milan", "rome",
            "sweden", "stockholm", "denmark", "copenhagen", "finland",
            "helsinki", "ireland", "dublin", "estonia", "tallinn",
            "poland", "warsaw", "portugal", "lisbon", "austria", "vienna",
            "belgium", "brussels", "switzerland", "zurich", "norway",
            "iceland", "czech", "prague", "hungary", "budapest",
            "romania", "bulgaria", "croatia", "slovenia", "latvia",
            "lithuania", "luxembourg", "malta", "cyprus", "greece",
            "athens", "serbia", "ukraine", "russia", "moscow",
        ]
        for marker in eu_markers:
            if marker in text:
                return "eu"

        # APAC
        apac_markers = [
            "singapore", "indonesia", "jakarta", "malaysia", "kuala lumpur",
            "thailand", "bangkok", "vietnam", "ho chi minh", "philippines",
            "manila", "india", "mumbai", "bangalore", "delhi", "hyderabad",
            "chennai", "pune", "japan", "tokyo", "osaka", "south korea",
            "seoul", "china", "beijing", "shanghai", "shenzhen", "hong kong",
            "taiwan", "taipei", "australia", "sydney", "melbourne",
            "new zealand", "auckland", "philippines", "manila",
        ]
        for marker in apac_markers:
            if marker in text:
                return "apac"

        # MEA
        mea_markers = [
            "nigeria", "lagos", "kenya", "nairobi", "south africa",
            "cape town", "johannesburg", "egypt", "cairo", "ghana",
            "accra", "ethiopia", "addis ababa", "morocco", "casablanca",
            "tunisia", "tunis", "uganda", "kampala", "tanzania",
            "dar es salaam", "rwanda", "kigali", "senegal", "dakar",
            "uae", "dubai", "abudhabi", "saudi arabia", "riyadh",
            "israel", "tel aviv", "jerusalem", "turkey", "istanbul",
            "qatar", "doha", "kuwait", "bahrain", "jordan", "amman",
            "lebanon", "beirut", "pakistan", "karachi", "lahore",
            "bangladesh", "dhaka", "sri lanka", "colombo",
        ]
        for marker in mea_markers:
            if marker in text:
                return "mea"

        # Latin America
        latam_markers = [
            "mexico", "mexico city", "brazil", "são paulo", "rio de janeiro",
            "argentina", "buenos aires", "chile", "santiago", "colombia",
            "bogotá", "peru", "lima", "uruguay", "montevideo",
        ]
        for marker in latam_markers:
            if marker in text:
                return "latam"

        return "na"

    def handle_error(self, failure):
        """Log failed requests but continue."""
        self.logger.error(f"Request failed: {failure.request.url}")
