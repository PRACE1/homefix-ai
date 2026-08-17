import os
import glob
import re

DOSSIER_DIR = "output/dossiers"
OUTPUT_FILE = "whitehat_outreach_campaign.md"

def unslugify(slug):
    # Convert stralis-aircraft to "Stralis Aircraft"
    return " ".join(word.capitalize() for word in slug.split('-'))

def generate_email(company_name, dossier_filename):
    email = f"""
### Target: **{company_name}**
**Attachment:** `{dossier_filename}` (PDF/Markdown)

**Subject:** Security Architecture Disclosure - {company_name} Data Sovereignty

Hi [Founder/CISO Name],

I am an independent security researcher tracking the extraction of sovereign intellectual property via cloud AI APIs. I recently analyzed {company_name}'s architecture footprint.

We compiled a white-hat vulnerability disclosure dossier specifically for {company_name} (attached). 

The core issue: Relying on centralized, foreign-hosted APIs (or unverified open-weight models) to process your proprietary engineering/hardware data creates a structural vulnerability. You are actively exposing your most critical IP to the exact entities aiming to dominate the edge compute layer.

We are not selling you software. We are distributing an open-source cryptographic protocol called HardPoint Grid to physical infrastructure companies so they can air-gap their intelligence and neutralize these vulnerabilities. 

You can review the full protocol manifesto here: [INSERT LOVABLE URL]

Please review the attached dossier with your engineering lead. I am available for a brief technical alignment next week if you need to implement the HardPoint defenses.

Best,
[Your Name]
HardPoint Grid
---
"""
    return email

def main():
    if not os.path.exists(DOSSIER_DIR):
        print(f"Error: {DOSSIER_DIR} not found.")
        return

    # Write output as an artifact in the brain folder
    brain_dir = r"C:\Users\R5 5600 GT\.gemini\antigravity\brain\a2f35421-cc3d-4788-87c3-690b86720784"
    out_path = os.path.join(brain_dir, OUTPUT_FILE)
    
    dossier_files = glob.glob(os.path.join(DOSSIER_DIR, "*.md"))
    
    if not dossier_files:
        print("No dossiers found.")
        return

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# HardPoint Grid - White-Hat Outreach Campaign\n\n")
        f.write("Here are the personalized emails for the successfully generated targets. Attach the respective dossier to each email and insert your Lovable URL.\n\n")
        
        for file_path in dossier_files:
            basename = os.path.basename(file_path)
            slug = os.path.splitext(basename)[0]
            company_name = unslugify(slug)
            
            email_text = generate_email(company_name, basename)
            f.write(email_text)

    print(f"Successfully generated outreach campaign for {len(dossier_files)} targets in {out_path}")

if __name__ == "__main__":
    main()
