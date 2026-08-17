"""
HardPoint Recon - Scrapy Settings
Optimized for respectful, sustainable scraping of public startup directories.
"""

BOT_NAME = "hardpoint_recon"

SPIDER_MODULES = ["hardpoint_recon.spiders"]
NEWSPIDER_MODULE = "hardpoint_recon.spiders"

# --- Crawl Behavior ---
ROBOTSTXT_OBEY = True
DOWNLOAD_DELAY = 2.5              # Be polite; 2.5s between requests
RANDOMIZE_DOWNLOAD_DELAY = 1.5    # Add jitter to avoid pattern detection
CONCURRENT_REQUESTS = 8
CONCURRENT_REQUESTS_PER_DOMAIN = 2

# --- Retry & Error Handling ---
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 408, 429]
DOWNLOAD_TIMEOUT = 30

# --- User Agent Rotation (Basic) ---
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/126.0.0.0 Safari/537.36"
)

# If you have a proxy service (BrightData, Smartproxy, etc.), configure it here:
# DOWNLOADER_MIDDLEWARES = {
#     "scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware": 1,
# }
# Or use a dedicated middleware like scrapy-rotating-proxies

# --- Item Pipelines ---
ITEM_PIPELINES = {
    "hardpoint_recon.pipelines.DuplicateFilterPipeline": 100,
    "hardpoint_recon.pipelines.HardPointScorePipeline": 200,
    "hardpoint_recon.pipelines.RegionOutputPipeline": 300,
}

# --- Output ---
FEEDS = {
    "%(name)s_%(time)s.json": {
        "format": "json",
        "encoding": "utf8",
        "store_empty": False,
        "indent": 2,
    },
}

# --- Logging ---
LOG_LEVEL = "INFO"

# --- Extensions ---
STATS_CLASS = "scrapy.statscollectors.MemoryStatsCollector"
