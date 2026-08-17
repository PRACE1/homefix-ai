"""
HardPoint Recon - Startup Item Definitions
"""
import scrapy


class StartupItem(scrapy.Item):
    """
    Data structure for scouted AI startups.
    Designed to capture everything needed for the HardPoint outreach playbook.
    """
    # Core Identity
    name = scrapy.Field()
    url = scrapy.Field()
    domain = scrapy.Field()

    # Regional & Sourcing Metadata
    region = scrapy.Field()           # na, eu, apac, mea, latam
    source = scrapy.Field()           # yc, eu-startups, techinasia, etc.
    source_url = scrapy.Field()       # URL where this startup was discovered

    # Company Profile
    description = scrapy.Field()
    tagline = scrapy.Field()
    industry = scrapy.Field()         # healthcare, legaltech, edtech, defense, fintech, telecom
    stage = scrapy.Field()            # seed, series_a, series_b, etc.
    founded = scrapy.Field()
    team_size = scrapy.Field()

    # Contact & Outreach
    website = scrapy.Field()
    linkedin = scrapy.Field()
    twitter = scrapy.Field()
    email = scrapy.Field()
    founders = scrapy.Field()         # List of founder names

    # HardPoint Scoring
    hardpoint_score = scrapy.Field()  # 0-100 calculated score
    score_breakdown = scrapy.Field()  # Dict explaining the score
    pain_signals = scrapy.Field()     # List of detected pain signals

    # Raw Data
    raw_html = scrapy.Field()
    scraped_at = scrapy.Field()

    # Energy Recon
    energy_threat_score = scrapy.Field()
    energy_category = scrapy.Field()
    energy_signals = scrapy.Field()
