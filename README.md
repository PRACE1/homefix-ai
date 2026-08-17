# HomeFix AI 🛠️ 
## Gemini Vision Powered Home Repair & Fair Contractor Bidding Platform

> **Build with Gemini XPRIZE Hackathon Submission 2026**

HomeFix AI is an intelligent computer vision platform that protects homeowners from contractor price gouging. Homeowners simply take a photograph of any household fault or structural damage (plumbing leak, electrical issue, drywall crack, roof damage). **Google Gemini Vision** analyzes the image, identifies the root problem, calculates standard regional labor and material cost benchmarks, and alerts local verified contractors for transparent, competitive bidding.

---

## 🌟 Key Features

1. **Multimodal Visual Fault Diagnosis (`Gemini 2.5 Flash Vision`):**
   - Instant visual identification across 50+ common residential repair scenarios.
   - Extracts severity rating, required materials, and estimated repair labor hours.

2. **Fair Price Benchmark Engine:**
   - Calculates baseline regional cost ranges to eliminate un-verified contractor markups.

3. **Contractor Dispatch & Bidding Router:**
   - Broadcasts structured job specifications to licensed local contractors who submit bids within transparent cost boundaries.

4. **Sovereign Risk & Supply Chain Intelligence (HardPoint Engine):**
   - Multi-directory web crawlers (`yellowpages.bw`, `dailynews.gov.bw`).
   - Fuzzy SADC cross-border entity triangulation using **Jaro-Winkler** and **Levenshtein** distance matching algorithms.
   - Government Gazette legal notice regex parser (Liquidations, Mortgages, Tender Awards).

---

## 🏗️ Architecture & Tech Stack

```
[ User Photo / Screenshot ]
            │
            ▼
[ Google Gemini 2.5 Flash Vision API ] ──> Visual Diagnosis & Severity Gauge
            │
            ▼
[ Fair-Price Benchmark Engine ] ────────> Material & Labor Rate Calculation
            │
            ▼
[ Contractor Dispatch & Bidding ] ──────> Transparent Competitive Bids
```

- **AI Core:** Google Gemini 2.5 Flash / 1.5 Vision (`google-genai` SDK)
- **Backend:** Python 3.11+, Pydantic, REST APIs
- **Algorithms:** Jaro-Winkler & Levenshtein String Distance
- **Frontend:** React, Vite, Vanilla CSS

---

## 🚀 Quickstart Guide

### 1. Clone & Setup Environment
```bash
git clone https://github.com/PRACE1/homefix-ai.git
cd homefix-ai
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set Gemini API Key
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

### 3. Run System Test Suite
```bash
python test_hardpoint_terminal.py
```

---

## 📄 License
MIT License - Open Source & Free to Use.
