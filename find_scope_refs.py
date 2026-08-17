import os

search_paths = [
    r"C:\Users\R5 5600 GT\.gemini\antigravity\brain\a2f35421-cc3d-4788-87c3-690b86720784",
    r"C:\Users\R5 5600 GT\.gemini\antigravity\scratch\hardpoint_recon"
]

keywords = ["screenshot", "contract", "vision", "ocr", "image", "scope"]

print("=== SEARCHING SCOPE & FEATURE REFERENCES ===")
for sp in search_paths:
    for root, dirs, files in os.walk(sp):
        for f in files:
            if f.endswith(('.md', '.py', '.txt', '.json')):
                fp = os.path.join(root, f)
                try:
                    with open(fp, 'r', encoding='utf-8', errors='ignore') as content:
                        text = content.read()
                        for kw in keywords:
                            if kw in text.lower():
                                print(f"Found '{kw}' in: {os.path.basename(fp)}")
                                idx = text.lower().find(kw)
                                snippet = text[max(0, idx-40):min(len(text), idx+120)].replace('\n', ' ')
                                print(f"  Snippet: ...{snippet}...\n")
                                break
                except Exception as e:
                    pass
