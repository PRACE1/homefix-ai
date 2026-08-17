import scrapy
import csv
import glob
import os
import json
from urllib.parse import urlparse

class DeepReconSpider(scrapy.Spider):
    name = "deep_recon"
    
    custom_settings = {
        "DOWNLOAD_DELAY": 3.0,
        "CONCURRENT_REQUESTS_PER_DOMAIN": 1,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 2,
        "AUTOTHROTTLE_MAX_DELAY": 10,
        "RETRY_TIMES": 2,
        "DOWNLOAD_TIMEOUT": 15,
        "ROBOTSTXT_OBEY": False, # Aggressive recon
        "USER_AGENT": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        # Output directly to deep_recon_targets.json
        "FEEDS": {
            "output/deep_recon_targets.jsonl": {
                "format": "jsonlines",
                "overwrite": True
            }
        }
    }

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        base_dir = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon\output"
        csv_files = glob.glob(os.path.join(base_dir, "energy_targets_*.csv"))
        targets_seen = set()
        self.start_urls = []
        self.meta_map = {}
        
        for file in csv_files:
            with open(file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    url = row.get("website", "").strip()
                    name = row.get("name") or row.get("\ufeffname", "Unknown")
                    category = row.get("energy_category", "unknown")
                    
                    if not url or url in targets_seen:
                        continue
                        
                    if not url.startswith("http"):
                        url = "https://" + url
                        
                    targets_seen.add(url)
                    self.start_urls.append(url)
                    self.meta_map[url] = {"company_name": name, "category": category, "target_url": url}
                    
        # Limit to 30 to avoid Windows select() FD exhaustion and ensure speed
        self.start_urls = self.start_urls[:30]
        
    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url,
                callback=self.parse,
                errback=self.errback,
                meta=self.meta_map[url],
                dont_filter=True
            )

    def parse(self, response):
        name = response.meta.get("company_name", "Unknown")
        category = response.meta.get("category", "unknown")
        url = response.meta.get("target_url", response.url)
        
        self.logger.info(f"Extracting deep recon for {name} ({url})")
        
        # Extract text from p, h1, h2, h3, li
        texts = response.xpath("//p//text() | //h1//text() | //h2//text() | //h3//text() | //li//text()").getall()
        clean_text = " ".join([t.strip() for t in texts if t.strip()])
        
        # Keep it somewhat bounded (e.g. first 10,000 chars of text)
        clean_text = clean_text[:10000]
        
        yield {
            "name": name,
            "category": category,
            "url": url,
            "scraped_text": clean_text
        }

    def errback(self, failure):
        self.logger.warning(f"Failed to scrape: {failure.request.url} - {failure.value}")
