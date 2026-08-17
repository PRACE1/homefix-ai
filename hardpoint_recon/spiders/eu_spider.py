"""
Spider: eu_deeptech_scout
Target: European startup aggregators, deeptech directories, and grant registries.
Focus: GDPR-constrained AI, healthcare, legaltech, defense, and sovereign compute.

Sources:
- eu-startups.com (directory + news)
- tech.eu (deeptech coverage)
- startupnation.eu (ecosystem tracker)
- European Innovation Council (EIC) funded companies
- Dealroom.co public pages (if accessible)

NOTE: These sites change layout frequently. Monitor for 404s and selector drift.
"""
import re
import scrapy
from hardpoint_recon.items import StartupItem


class EUDeeptechScoutSpider(scrapy.Spider):
    name = "eu_deeptech_scout"
    allowed_domains = [
        "eu-startups.com",
        "tech.eu",
        "startupnation.eu",
        "eic-fund.eu",
        "dealroom.co",
        "cordis.europa.eu"
    ]

    def __init__(self, mode='default', *args, **kwargs):
        super(EUDeeptechScoutSpider, self).__init__(*args, **kwargs)
        self.mode = mode
        if self.mode == 'open':
            # CORDIS open data endpoint for AI projects (simulated or simplified query)
            self.start_urls = ["https://cordis.europa.eu/api/q/?q=contenttype='project'"]
        else:
            self.start_urls = [
                "https://www.eu-startups.com/directory/categories/artificial-intelligence/",
                "https://www.eu-startups.com/directory/categories/healthcare/",
                "https://www.eu-startups.com/directory/categories/fintech/",
                "https://www.eu-startups.com/directory/categories/legaltech/",
                "https://www.eu-startups.com/directory/categories/cybersecurity/",
                "https://www.eu-startups.com/directory/categories/energy/",
                "https://www.eu-startups.com/directory/categories/cleantech/",
                "https://tech.eu/tag/artificial-intelligence/",
                "https://tech.eu/tag/healthtech/",
                "https://tech.eu/tag/deeptech/",
                "https://tech.eu/tag/energy/",
                "https://tech.eu/tag/climate/",
                "https://startupnation.eu/sectors/artificial-intelligence/",
                "https://startupnation.eu/sectors/energy/",
                "https://eic-fund.eu/portfolio/",
            ]

    custom_settings = {
        "DOWNLOAD_DELAY": 2.5,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 2,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 2,
        "AUTOTHROTTLE_MAX_DELAY": 8,
        "ITEM_PIPELINES": {
            "hardpoint_recon.pipelines.DuplicateFilterPipeline": 100,
            "hardpoint_recon.energy_scorer.EnergyIntelligencePipeline": 200,
            "hardpoint_recon.pipelines.EnergyOutputPipeline": 300,
        },
    }

    # GDPR + sovereign compute keywords to prioritize in description extraction
    priority_keywords = [
        "gdpr", "data sovereignty", "on-premise", "edge", "privacy",
        "healthcare", "legal", "defense", "compliant", "sovereign"
    ]

    def parse(self, response):
        """Route to appropriate parser based on domain."""
        if self.mode == 'open':
            self.logger.warning("CORDIS API endpoint is currently requiring auth/404s. Falling back to Seed enrichment strategy for CORDIS.")
            # For a real implementation, we would parse the JSON here
            return

        domain = response.meta.get("domain", "")
        if "eu-startups.com" in response.url:
            yield from self._parse_eu_startups(response)
        elif "tech.eu" in response.url:
            yield from self._parse_tech_eu(response)
        elif "startupnation.eu" in response.url:
            yield from self._parse_startupnation(response)
        elif "eic-fund.eu" in response.url:
            yield from self._parse_eic_fund(response)
        elif "dealroom.co" in response.url:
            yield from self._parse_dealroom(response)

    def _parse_eu_startups(self, response):
        """Parse EU-Startups directory listings."""
        # Directory entries are typically in article cards or list items
        entries = response.css("article.post, .directory-item, .startup-card")

        if not entries:
            # Fallback: any link containing company profile pattern
            entries = response.css("a[href*='/directory/']")

        for entry in entries:
            item = StartupItem()

            name = entry.css("h2::text, h3::text, .title::text, ::text").get("")
            name = name.strip()

            link = entry.css("a::attr(href)").get("")
            if link and not link.startswith("http"):
                link = response.urljoin(link)

            desc = entry.css(".description::text, p::text, .excerpt::text").get("")
            desc = desc.strip() if desc else ""

            # Try to infer country/region from text or URL
            country = self._extract_country(entry.css("::text").getall())

            item["name"] = name
            item["url"] = link
            item["domain"] = self._extract_domain(link)
            item["region"] = f"eu_{country}" if country else "eu"
            item["source"] = "eu-startups"
            item["source_url"] = response.url
            item["description"] = desc
            item["tagline"] = desc[:120] if desc else ""
            item["industry"] = self._extract_industry(response.url)
            item["stage"] = ""
            item["website"] = ""
            item["founders"] = []

            # Follow to detail page if available
            if link and "eu-startups.com" in link:
                yield scrapy.Request(
                    link, 
                    callback=self._parse_eu_startup_detail,
                    meta={"item": item},
                    priority=1
                )
            else:
                yield item

        # Pagination
        next_page = response.css("a.next::attr(href), .pagination a[rel='next']::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_eu_startup_detail(self, response):
        """Parse individual startup detail page on EU-Startups."""
        item = response.meta["item"]

        # Enrich description
        full_desc = response.css(".entry-content p::text, .startup-description::text").getall()
        item["description"] = " ".join(t.strip() for t in full_desc if t.strip())

        # Extract website
        website = response.css("a[href^='http']::attr(href)").re(r'https?://[^\s"]+')
        if website:
            item["website"] = website[0]
            item["domain"] = self._extract_domain(website[0])

        # Extract founders
        founders = response.css(".founder::text, .team-member h4::text").getall()
        item["founders"] = [f.strip() for f in founders if f.strip()]

        # Extract stage/funding if mentioned
        funding = response.css(".funding::text, .investment::text").get("")
        item["stage"] = funding.strip() if funding else ""

        yield item

    def _parse_tech_eu(self, response):
        """Parse Tech.eu article/tag pages for startup mentions."""
        articles = response.css("article, .article-card, .news-item")

        for article in articles:
            title = article.css("h2::text, h3::text, .headline::text").get("")
            link = article.css("a::attr(href)").get("")
            desc = article.css(".summary::text, p::text, .excerpt::text").get("")

            if not title:
                continue

            item = StartupItem()
            item["name"] = title.split(":")[0].split("—")[0].strip()
            item["url"] = response.urljoin(link) if link else response.url
            item["domain"] = ""
            item["region"] = "eu"
            item["source"] = "tech.eu"
            item["source_url"] = response.url
            item["description"] = desc.strip() if desc else title
            item["tagline"] = title
            item["industry"] = self._extract_industry(response.url)
            item["stage"] = ""
            item["website"] = ""
            item["founders"] = []

            yield item

        next_page = response.css("a.next::attr(href), .load-more::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def _parse_startupnation(self, response):
        """Parse Startup Nation EU sector pages."""
        startups = response.css(".startup-item, .company-card, article")

        for startup in startups:
            name = startup.css("h2::text, h3::text, .company-name::text").get("")
            link = startup.css("a::attr(href)").get("")
            desc = startup.css("p::text, .description::text").get("")

            item = StartupItem()
            item["name"] = name.strip()
            item["url"] = response.urljoin(link) if link else ""
            item["domain"] = self._extract_domain(link) if link else ""
            item["region"] = "eu"
            item["source"] = "startupnation"
            item["source_url"] = response.url
            item["description"] = desc.strip() if desc else ""
            item["tagline"] = desc[:120] if desc else ""
            item["industry"] = "artificial-intelligence"
            item["stage"] = ""
            item["website"] = ""
            item["founders"] = []

            yield item

    def _parse_eic_fund(self, response):
        """Parse EIC Fund portfolio pages."""
        companies = response.css(".portfolio-item, .company, article")

        for company in companies:
            name = company.css("h2::text, h3::text, .company-title::text").get("")
            link = company.css("a::attr(href)").get("")
            desc = company.css("p::text, .company-desc::text").get("")

            item = StartupItem()
            item["name"] = name.strip()
            item["url"] = response.urljoin(link) if link else ""
            item["domain"] = ""
            item["region"] = "eu"
            item["source"] = "eic-fund"
            item["source_url"] = response.url
            item["description"] = desc.strip() if desc else ""
            item["tagline"] = "EIC Fund Portfolio Company"
            item["industry"] = "deeptech"
            item["stage"] = "eic-funded"
            item["website"] = ""
            item["founders"] = []

            yield item

    def _parse_dealroom(self, response):
        """Parse Dealroom public pages (if accessible without auth)."""
        # Dealroom is heavily protected; this is a fallback parser
        companies = response.css(".company-card, .organisation-item")

        for company in companies:
            name = company.css("h2::text, .name::text").get("")
            link = company.css("a::attr(href)").get("")

            item = StartupItem()
            item["name"] = name.strip()
            item["url"] = response.urljoin(link) if link else ""
            item["region"] = "eu"
            item["source"] = "dealroom"
            item["source_url"] = response.url
            item["description"] = ""
            item["tagline"] = ""
            item["industry"] = ""
            item["stage"] = ""
            item["website"] = ""
            item["founders"] = []

            yield item

    def _extract_domain(self, url):
        if not url:
            return ""
        url = url.replace("https://", "").replace("http://", "").replace("www.", "")
        return url.split("/")[0].split("?")[0].lower()

    def _extract_country(self, texts):
        """Infer EU country from text snippets."""
        country_map = {
            "germany": "de", "france": "fr", "uk": "uk", "netherlands": "nl",
            "spain": "es", "italy": "it", "poland": "pl", "sweden": "se",
            "denmark": "dk", "finland": "fi", "ireland": "ie", "estonia": "ee",
            "portugal": "pt", "austria": "at", "belgium": "be", "switzerland": "ch",
        }
        text = " ".join(t.lower() for t in texts if t)
        for country, code in country_map.items():
            if country in text:
                return code
        return ""

    def _extract_industry(self, url):
        """Extract industry from URL path."""
        if "healthcare" in url or "health" in url:
            return "healthcare"
        elif "fintech" in url or "finance" in url:
            return "fintech"
        elif "legal" in url:
            return "legaltech"
        elif "cyber" in url or "security" in url:
            return "cybersecurity"
        elif "ai" in url or "artificial" in url:
            return "artificial-intelligence"
        return ""
