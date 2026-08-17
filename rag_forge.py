import os
import json
import time
import re
from google import genai
from dotenv import load_dotenv

load_dotenv()

# Setup paths
BASE_DIR = r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
JSONL_PATH = os.path.join(BASE_DIR, "output", "deep_recon_targets.jsonl")
DOSSIER_DIR = os.path.join(BASE_DIR, "output", "dossiers")
THEORY_PATH = r"C:\Users\R5 5600 GT\.gemini\antigravity\brain\a2f35421-cc3d-4788-87c3-690b86720784\gunpowder_theory.md"

os.makedirs(DOSSIER_DIR, exist_ok=True)

import glob
import csv

def slugify(value):
    value = str(value).lower()
    return re.sub(r'[-\s]+', '-', re.sub(r'[^\w\s-]', '', value)).strip('-_')

def main():
    # 1. Load the strategic context (Gunpowder Theory)
    with open(THEORY_PATH, "r", encoding="utf-8") as f:
        gunpowder_theory = f.read()

    # 2. Load the scraped targets
    targets = []
    if os.path.exists(JSONL_PATH):
        with open(JSONL_PATH, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    targets.append(json.loads(line))
    
    if not targets:
        print("No targets found in deep_recon_targets.jsonl")
        return

    print(f"Loaded {len(targets)} targets for RAG Forge processing.")

    # 2.5 Resolve Unknown names via CSVs
    csv_files = glob.glob(os.path.join(BASE_DIR, "output", "energy_targets_*.csv"))
    url_to_name = {}
    for file in csv_files:
        with open(file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                u = row.get("website", "").strip()
                n = row.get("name") or row.get("\ufeffname")
                if u and n:
                    # Strip http/https and www for loose matching
                    clean_u = u.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
                    url_to_name[clean_u] = n

    for target in targets:
        if target.get("name") in ["Unknown", "unknown", None]:
            target_url = target.get("url", "")
            clean_t_u = target_url.replace("https://", "").replace("http://", "").replace("www.", "").strip("/")
            # Find matching domain
            for clean_u, n in url_to_name.items():
                if clean_u in clean_t_u or clean_t_u in clean_u:
                    target["name"] = n
                    break

    # 3. Initialize Gemini
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("ERROR: GEMINI_API_KEY environment variable not found.")
        return
        
    client = genai.Client() # Uses GEMINI_API_KEY from env

    SYSTEM_INSTRUCTION = """
    You are a White-Hat Strategic Analyst evaluating critical hard-tech companies on behalf of an open-source movement called HardPoint Grid.
    You must adopt the persona of a brilliant, ruthless, truth-telling strategist (Senior Partner Mode). No fluff. No corporate boilerplate.
    
    You will be provided with:
    1. The 'Gunpowder Theory of AI' (our core strategic worldview).
    2. The raw website copy and metadata of a specific startup target.
    
    Your goal is to generate a 'Strategic Vulnerability Disclosure' on this startup.
    The disclosure should be written in GitHub-flavored markdown.
    
    Structure:
    # 1. Extraction Risk (The Diagnosis)
    Analyze their proprietary assets and operational model. If they use cloud-based APIs (OpenAI/Meta/Anthropic), what specific IP, telemetry, or sovereign data are they risking leaking back to the 'ports' of the metropole? How does the Gunpowder Theory apply to them specifically?
    
    # 2. The Open-Source Blueprint (The Cure)
    How does the HardPoint Grid Open-Source Architecture solve their existential problem? Advise them to build and deploy air-gapped, sovereign edge-compute infrastructure using the HardPoint blueprint. Emphasize that we are NOT a vendor; we are providing the architectural blueprint to save their IP from cloud extraction. Tell them to lock down their grid.
    
    Keep it sharp, under 400 words. Brutally honest.
    """

    for target in targets:
        name = target.get("name", "Unknown")
        category = target.get("category", "unknown")
        url = target.get("url", "unknown")
        scraped_text = target.get("scraped_text", "")
        
        # Skip if no real text
        if len(scraped_text) < 50:
            print(f"Skipping {name} (insufficient scraped text)")
            continue
            
        print(f"Forging dossier for: {name}...")
        
        prompt = f"""
        STRATEGIC CONTEXT:
        {gunpowder_theory}
        
        TARGET COMPANY:
        Name: {name}
        Category: {category}
        URL: {url}
        Raw Scraped Text:
        {scraped_text}
        """
        
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model='gemini-1.5-flash',
                    contents=prompt,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=SYSTEM_INSTRUCTION,
                        temperature=0.4,
                    )
                )
                
                slug = slugify(name)
                out_path = os.path.join(DOSSIER_DIR, f"{slug}.md")
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(response.text)
                print(f"  -> Saved {out_path}")
                time.sleep(5) # Base rate limit protection
                break # Success, break out of retry loop
                
            except Exception as e:
                if '429' in str(e) or 'RESOURCE_EXHAUSTED' in str(e):
                    if attempt < max_retries - 1:
                        print(f"  -> Rate limited (429). Sleeping 35 seconds before retry {attempt+1}/{max_retries}...")
                        time.sleep(35)
                        continue
                print(f"  -> Error generating dossier for {name}: {e}")
                break # Break on non-429 errors or max retries exceeded

if __name__ == "__main__":
    main()
