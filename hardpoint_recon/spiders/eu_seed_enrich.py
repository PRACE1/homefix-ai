import scrapy
import csv
import os
from hardpoint_recon.items import StartupItem

class EuSeedEnrichSpider(scrapy.Spider):
    name = "eu_seed_enrich"
    
    def start_requests(self):
        seed_file = os.path.join(self.settings.get('PROJECT_ROOT', '.'), 'seeds', 'eu_seeds.csv')
        if not os.path.exists(seed_file):
            # Fallback path if run from root
            seed_file = 'seeds/eu_seeds.csv'
            
        if not os.path.exists(seed_file):
            self.logger.error(f"Seed file not found: {seed_file}. Please create it and paste URLs.")
            return

        with open(seed_file, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if not row:
                    continue
                url = row[0].strip()
                if not url.startswith('http'):
                    url = 'https://' + url
                yield scrapy.Request(url, callback=self.parse_company, meta={'source_url': url})

    def parse_company(self, response):
        item = StartupItem()
        item["name"] = self._extract_name(response)
        item["url"] = response.url
        item["domain"] = response.url.split("/")[2]
        item["region"] = "eu"
        item["source"] = "eu-seed"
        item["source_url"] = response.meta.get("source_url", response.url)
        
        # Best-effort extraction
        desc = " ".join(response.css('meta[name="description"]::attr(content)').getall() + response.css('p::text').getall()[:10])
        item["description"] = desc.strip()
        item["tagline"] = response.css('title::text').get("").strip()
        
        # Industry and other fields won't be perfect from random websites
        item["industry"] = "Unknown (Seed)"
        item["stage"] = "Unknown"
        item["founded"] = ""
        item["team_size"] = ""
        item["website"] = response.url
        item["linkedin"] = response.css('a[href*="linkedin.com/company/"]::attr(href)').get("")
        item["twitter"] = response.css('a[href*="twitter.com/"]::attr(href), a[href*="x.com/"]::attr(href)').get("")
        item["email"] = response.css('a[href^="mailto:"]::attr(href)').get("").replace("mailto:", "")
        item["founders"] = []
        
        yield item

    def _extract_name(self, response):
        # Try to get the name from the title or URL
        title = response.css('title::text').get("")
        if title:
            return title.split('-')[0].split('|')[0].strip()
        return response.url.split("/")[2]
