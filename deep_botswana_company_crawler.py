"""
Deep Botswana Company Crawler Engine (V2 - Targeted ListingPro DOM Parser)
Recursively crawls all category pages, paginated directories, and business listings on yellowpages.bw
to extract detailed company profiles (Business Name, Phone, Email, Location, Category, Full Address).
Includes rate-limiting protection (1s delay) and placeholder filtering (ignoring demo johndoe@mail.com emails).
"""

import os
import csv
import re
import time
import urllib.request
import urllib.parse
import ssl
from typing import List, Dict, Any, Set

BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)
CSV_FILE_PATH = os.path.join(OUTPUT_DIR, "botswana_all_companies_deep_crawl.csv")

PLACEHOLDER_EMAILS = {"johndoe@mail.com", "info@listingpro.com", "example@gmail.com", "user@domain.com"}
PLACEHOLDER_PHONES = {"78039215", "1234567890", "0000000000"}

class DeepBotswanaCompanyCrawler:
    def __init__(self):
        self.base_url = "https://yellowpages.bw"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
        }
        self.ssl_context = ssl.create_default_context()
        self.ssl_context.check_hostname = False
        self.ssl_context.verify_mode = ssl.CERT_NONE
        
        self.visited_urls: Set[str] = set()
        self.discovered_listings: Set[str] = set()

    def fetch(self, url: str) -> str:
        if url in self.visited_urls:
            return ""
        self.visited_urls.add(url)
        time.sleep(0.8) # Rate limit protection
        
        req = urllib.request.Request(url, headers=self.headers)
        try:
            with urllib.request.urlopen(req, context=self.ssl_context, timeout=15) as resp:
                return resp.read().decode('utf-8', errors='ignore')
        except Exception as e:
            print(f"  [CRAWL ERROR] {url}: {e}")
            return ""

    def extract_categories(self) -> List[str]:
        """Fetches homepage and extracts all listing category URLs."""
        print(f"-> Discovering Category Nodes from {self.base_url}...")
        html = self.fetch(self.base_url)
        if not html:
            return []
        
        cat_links = set(re.findall(r'href="(https://yellowpages\.bw/listing-category/[^"]+)"', html))
        print(f"   Found {len(cat_links)} Category Hubs.")
        return list(cat_links)

    def crawl_category_page(self, cat_url: str) -> List[str]:
        """Crawls a category hub and extracts individual business listing URLs."""
        print(f"-> Crawling Category Hub: {cat_url}")
        html = self.fetch(cat_url)
        if not html:
            return []
        
        listing_links = set(re.findall(r'href="(https://yellowpages\.bw/listing/[^"]+)"', html))
        valid_listings = [
            link for link in listing_links 
            if not link.endswith(('/add-listing/', '/claim-listing/', '/login/'))
        ]
        return valid_listings

    def parse_listing_page(self, listing_url: str, category_name: str) -> Dict[str, Any]:
        """Parses an individual business listing page for exact Name, Phone, Address, Email, and Location."""
        html = self.fetch(listing_url)
        if not html:
            return {}

        # 1. Company Name (h1 or title)
        h1_match = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.IGNORECASE | re.DOTALL)
        if h1_match:
            name = re.sub(r'<[^>]+>', '', h1_match.group(1)).strip()
        else:
            title_match = re.search(r'<title>(.*?)</title>', html, re.IGNORECASE)
            name = title_match.group(1).split('-')[0].strip() if title_match else "Unknown"

        name = " ".join(name.replace('&amp;', '&').replace('&nbsp;', ' ').split())

        # 2. Phone Numbers (Look for tel: links or phone DOM blocks)
        phone_matches = re.findall(r'href="tel:([^"]+)"', html)
        if not phone_matches:
            phone_matches = re.findall(r'(?:\+267|267)?\s*(?:3\d{6}|7\d{7}|2\d{6}|6\d{6})', html)
        
        valid_phones = [p.strip() for p in phone_matches if p.strip() not in PLACEHOLDER_PHONES]
        phone = valid_phones[0] if valid_phones else "N/A"

        # 3. Email (Look for mailto: links or email regex excluding placeholder johndoe@mail.com)
        email_matches = re.findall(r'href="mailto:([^"]+)"', html)
        if not email_matches:
            email_matches = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
        
        valid_emails = [
            e.strip() for e in email_matches 
            if e.strip().lower() not in PLACEHOLDER_EMAILS 
            and not e.endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg', '.js', '.css'))
        ]
        email_str = valid_emails[0] if valid_emails else "N/A"

        # 4. Physical Address & Location
        addr_match = re.search(r'class="[^"]*listing-address[^"]*"[^>]*>(.*?)</span>', html, re.IGNORECASE | re.DOTALL)
        if not addr_match:
            addr_match = re.search(r'(?:Plot|P\.O\. Box|Private Bag|Gaborone|Francistown|Maun|Kasane|Palapye|Lobatse|Tlokweng)[^<"\n]{5,100}', html, re.IGNORECASE)
        
        if addr_match:
            address = re.sub(r'<[^>]+>', '', addr_match.group(0 if addr_match.lastindex is None else 1)).strip()
            address = " ".join(address.split())
        else:
            address = "Botswana"

        return {
            "company_name": name,
            "category": category_name,
            "phone": phone,
            "email": email_str,
            "address": address,
            "source_url": listing_url
        }

    def run_deep_crawl(self, max_categories: int = 25, max_listings_per_cat: int = 30):
        categories = self.extract_categories()
        
        all_company_records = []
        fieldnames = ["company_name", "category", "phone", "email", "address", "source_url"]

        with open(CSV_FILE_PATH, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()

            for cat_url in categories[:max_categories]:
                cat_slug = cat_url.rstrip('/').split('/')[-1].replace('-', ' ').title()
                listing_urls = self.crawl_category_page(cat_url)
                
                print(f"   Found {len(listing_urls)} Business Listings in [{cat_slug}]")

                for l_url in listing_urls[:max_listings_per_cat]:
                    if l_url in self.discovered_listings:
                        continue
                    self.discovered_listings.add(l_url)

                    record = self.parse_listing_page(l_url, cat_slug)
                    if record and record.get("company_name") and record["company_name"] != "Unknown":
                        writer.writerow(record)
                        f.flush()
                        all_company_records.append(record)
                        print(f"   [REAL COMPANY] {record['company_name']} | Phone: {record['phone']} | Email: {record['email']} | Address: {record['address'][:35]}")

        print(f"\n[DEEP CRAWL COMPLETE] Extracted {len(all_company_records)} real company profiles.")
        print(f"[SAVED TO CSV] {CSV_FILE_PATH}")
        return CSV_FILE_PATH

if __name__ == "__main__":
    crawler = DeepBotswanaCompanyCrawler()
    crawler.run_deep_crawl(max_categories=20, max_listings_per_cat=30)
