"""
Spider: apac_mea_scout
Target: Regional tech news, incubator directories, and startup aggregators
across APAC (Southeast Asia, India, East Asia) and MEA (Middle East, Africa).

Focus: AI startups in healthcare, fintech, edtech, and telecom where
data sovereignty and compute costs are acute concerns.

Sources:
- e27.co (Southeast Asia startup database)
- inc42.com (India startup news + database)
- techinasia.com (Asia-wide coverage)
- disrupt-africa.com (Africa tech)
- mena.things.news or Wamda (MENA region)
- YourStory (India)
- DealStreetAsia (APAC funding)

NOTE: Many APAC sites use aggressive anti-bot. Respect robots.txt and
use conservative crawl rates. Consider proxy rotation for scale.
"""
import re
import scrapy
from hardpoint_recon.items import StartupItem


class APACMEAScoutSpider(scrapy.Spider):
    name = "apac_mea_scout"

    # Broad domain list; spiders route by domain in parse()
    allowed_domains = [
        "e27.co",
        "inc42.com",
        "techinasia.com",
        "disrupt-africa.com",
        "wamda.com",
        "yourstory.com",
        "dealstreetasia.com",
        "thebridge.jp",         # Japan
        "beincrypto.com",       # Occasionally covers startups
        "analyticsindiamag.com",
    ]

    start_urls = [
        # e27 - AI / Health / Fintech tags
        "https://e27.co/tag/artificial-intelligence/",
        "https://e27.co/tag/healthtech/",
        "https://e27.co/tag/fintech/",
        "https://e27.co/tag/edtech/",
        "https://e27.co/tag/energy/",
        "https://e27.co/tag/cleantech/",

        # Inc42 - AI & Deeptech
        "https://inc42.com/tag/artificial-intelligence/",
        "https://inc42.com/tag/healthtech/",
        "https://inc42.com/tag/electric-vehicles/",
        "https://inc42.com/tag/cleantech/",
        "https://inc42.com/startups/",

        # TechInAsia
        "https://www.techinasia.com/tag/artificial-intelligence",
        "https://www.techinasia.com/tag/healthtech",
        "https://www.techinasia.com/tag/fintech",
        "https://www.techinasia.com/tag/greentech",
        "https://www.techinasia.com/tag/electric-vehicles",

        # Disrupt Africa
        "https://disrupt-africa.com/category/artificial-intelligence/",
        "https://disrupt-africa.com/category/fintech/",
        "https://disrupt-africa.com/category/healthtech/",
        "https://disrupt-africa.com/category/energy/",

        # Wamda (MENA)
        "https://www.wamda.com/sector/artificial-intelligence",
        "https://www.wamda.com/sector/health",
        "https://www.wamda.com/sector/fintech",
        "https://www.wamda.com/sector/cleantech",

        # YourStory (India)
        "https://yourstory.com/tag/artificial-intelligence",
        "https://yourstory.com/tag/healthtech",
        "https://yourstory.com/tag/fintech",
        "https://yourstory.com/tag/clean-tech",
        "https://yourstory.com/tag/ev",

        # The Bridge (Japan)
        "https://thebridge.jp/keyword/ai",
        "https://thebridge.jp/keyword/healthcare",
        "https://thebridge.jp/keyword/cleantech",
    ]

    custom_settings = {
        "DOWNLOAD_DELAY": 3.0,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 3,
        "AUTOTHROTTLE_MAX_DELAY": 12,
        "RETRY_TIMES": 5,
        "DOWNLOAD_TIMEOUT": 45,
        "ITEM_PIPELINES": {
            "hardpoint_recon.pipelines.DuplicateFilterPipeline": 100,
            "hardpoint_recon.energy_scorer.EnergyIntelligencePipeline": 200,
            "hardpoint_recon.pipelines.EnergyOutputPipeline": 300,
        },
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Track seen to avoid duplicates across overlapping sources
        self.seen_names = set()

    def parse(self, response):
        """Route to domain-specific parser."""
        if "e27.co" in response.url:
            yield from self._parse_e27(response)
        elif "inc42.com" in response.url:
            yield from self._parse_inc42(response)
        elif "techinasia.com" in response.url:
            yield from self._parse_techinasia(response)
        elif "disrupt-africa.com" in response.url:
            yield from self._parse_disrupt_africa(response)
        elif "wamda.com" in response.url:
            yield from self._parse_wamda(response)
        elif "yourstory.com" in response.url:
            yield from self._parse_yourstory(response)
        elif "thebridge.jp" in response.url:
            yield from self._parse_thebridge(response)

    def _create_item(self, name, link, desc, region, source, response):
        """Helper to create consistent StartupItem."""
        name = name.strip() if name else ""
        if not name or name.lower() in self.seen_names:
            return None
        self.seen_names.add(name.lower())

        item = StartupItem()
        item["name"] = name
        item["url"] = response.urljoin(link) if link else response.url
        item["domain"] = self._extract_domain(link) if link else ""
        item["region"] = region
        item["source"] = source
        item["source_url"] = response.url
        item["description"] = desc.strip() if desc else ""
        item["tagline"] = desc[:120] if desc else ""
        item["industry"] = self._infer_industry(response.url, desc or "")
        item["stage"] = ""
        item["website"] = ""
        item["founders"] = []
        return item

    def _parse_e27(self, response):
        """Parse e27.co article and company listings."""
        entries = response.css("article, .post-item, .company-item")

        for entry in entries:
            name = entry.css("h2::text, h3::text, .title::text").get("")
            link = entry.css("a::attr(href)").get("")
            desc = entry.css("p::text, .excerpt::text, .summary::text").get("")

            item = self._create_item(name, link, desc, "apac", "e27", response)
            if item:
                # e27 covers SEA broadly; try to narrow region
                if any(c in (desc or "").lower() for c in ["singapore", "indonesia", "malaysia", "thailand", "vietnam", "philippines"]):
                    item["region"] = "apac_sea"
                elif "india" in (desc or "").lower():
                    item["region"] = "apac_in"
                yield item

        next_page = response.css("a.next::attr(href), .pagination a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_inc42(self, response):
        """Parse Inc42 articles and startup database entries."""
        entries = response.css("article, .startup-card, .news-item")

        for entry in entries:
            name = entry.css("h2::text, h3::text, .headline::text").get("")
            link = entry.css("a::attr(href)").get("")
            desc = entry.css("p::text, .summary::text").get("")

            item = self._create_item(name, link, desc, "apac_in", "inc42", response)
            if item:
                yield item

        next_page = response.css("a[rel='next']::attr(href), .load-more::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_techinasia(self, response):
        """Parse TechInAsia articles."""
        entries = response.css("article, .post-card, .article-item")

        for entry in entries:
            name = entry.css("h2::text, h3::text, .title::text").get("")
            link = entry.css("a::attr(href)").get("")
            desc = entry.css("p::text, .excerpt::text").get("")

            item = self._create_item(name, link, desc, "apac", "techinasia", response)
            if item:
                yield item

        next_page = response.css("a.next::attr(href), .pagination a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_disrupt_africa(self, response):
        """Parse Disrupt Africa coverage."""
        entries = response.css("article, .post, .startup-item")

        for entry in entries:
            name = entry.css("h2::text, h3::text, .entry-title::text").get("")
            link = entry.css("a::attr(href)").get("")
            desc = entry.css("p::text, .entry-summary::text").get("")

            item = self._create_item(name, link, desc, "mea_africa", "disrupt-africa", response)
            if item:
                # Try to extract country
                country = self._extract_african_country(desc or "")
                if country:
                    item["region"] = f"mea_{country}"
                yield item

        next_page = response.css("a.next::attr(href), .nav-previous a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_wamda(self, response):
        """Parse Wamda (MENA) startup profiles."""
        entries = response.css("article, .startup, .company-card")

        for entry in entries:
            name = entry.css("h2::text, h3::text, .name::text").get("")
            link = entry.css("a::attr(href)").get("")
            desc = entry.css("p::text, .description::text").get("")

            item = self._create_item(name, link, desc, "mea_mena", "wamda", response)
            if item:
                yield item

        next_page = response.css("a.next::attr(href), .pagination a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_yourstory(self, response):
        """Parse YourStory (India) articles."""
        entries = response.css("article, .story-card, .news-item")

        for entry in entries:
            name = entry.css("h2::text, h3::text, .title::text").get("")
            link = entry.css("a::attr(href)").get("")
            desc = entry.css("p::text, .summary::text").get("")

            item = self._create_item(name, link, desc, "apac_in", "yourstory", response)
            if item:
                yield item

        next_page = response.css("a[rel='next']::attr(href), .load-more::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_thebridge(self, response):
        """Parse The Bridge (Japan) articles."""
        entries = response.css("article, .post, .news-item")

        for entry in entries:
            name = entry.css("h2::text, h3::text, .title::text").get("")
            link = entry.css("a::attr(href)").get("")
            desc = entry.css("p::text, .summary::text").get("")

            item = self._create_item(name, link, desc, "apac_jp", "thebridge", response)
            if item:
                yield item

        next_page = response.css("a.next::attr(href), .pagination a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _extract_domain(self, url):
        if not url:
            return ""
        url = url.replace("https://", "").replace("http://", "").replace("www.", "")
        return url.split("/")[0].split("?")[0].lower()

    def _infer_industry(self, url, desc):
        text = (url + " " + desc).lower()
        if "health" in text or "medical" in text or "clinical" in text:
            return "healthcare"
        elif "fintech" in text or "finance" in text or "banking" in text:
            return "fintech"
        elif "legal" in text or "law" in text:
            return "legaltech"
        elif "defense" in text or "military" in text or "security" in text:
            return "defense"
        elif "telecom" in text or "5g" in text or "network" in text:
            return "telecom"
        elif "edtech" in text or "education" in text:
            return "edtech"
        elif "ai" in text or "artificial" in text or "machine learning" in text:
            return "artificial-intelligence"
        return ""

    def _extract_african_country(self, text):
        countries = {
            "nigeria": "ng", "kenya": "ke", "south africa": "za", "egypt": "eg",
            "ghana": "gh", "ethiopia": "et", "morocco": "ma", "tunisia": "tn",
            "uganda": "ug", "tanzania": "tz", "rwanda": "rw", "senegal": "sn",
        }
        text = text.lower()
        for country, code in countries.items():
            if country in text:
                return code
        return ""
