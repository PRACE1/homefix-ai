import csv
import os

INPUT_FILE = "output/energy_targets_na.csv"
OUTPUT_FILE = "outreach_campaign.md"
TARGET_COUNT = 10

def generate_email(company_name, category, tagline, description):
    # Customize the hook based on the energy category
    if category == "nuclear":
        hook = f"Given that {company_name} is operating in the nuclear space, I imagine NRC compliance, absolute data sovereignty, and air-gapped security are hard requirements for your compute."
    elif category == "grid":
        hook = f"Given that {company_name} is dealing with grid-scale infrastructure, I imagine protecting intellectual property and maintaining strict data localization away from public cloud APIs is critical."
    elif category == "hard_tech":
        hook = f"With {company_name} building advanced hardware, I imagine your IP is your biggest moat and sending proprietary engineering data to public LLM endpoints is a non-starter."
    else:
        hook = f"For a deep-tech company like {company_name}, I imagine data sovereignty and protecting your core IP from public AI APIs is a hard requirement."

    email = f"""
### Target: **{company_name}**
**Category:** {category.upper()}
**Tagline:** {tagline}

**Subject:** Air-gapped AI execution for {company_name}

Hi [Name],

I've been following what you're building at {company_name}. {hook}

I am building HardPoint Grid—a local, zero-egress compute environment. It allows companies in highly regulated spaces to run advanced LLMs and AI workloads entirely offline, with zero connection to the external internet.

I’m currently pre-launch and looking for early technical partners who have strict air-gapped requirements. I’ve attached the raw Technical Architecture Blueprint so your engineering team can verify the zero-copy memory and network isolation mechanisms.

Are you open to a brief 10-minute technical rundown next Thursday?

Best,
[Your Name]
HardPoint Grid
---
"""
    return email

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    targets = []
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                score = int(row.get("energy_threat_score", 0))
            except ValueError:
                score = 0
            if score > 0:
                targets.append((score, row))

    # Sort by score descending
    targets.sort(key=lambda x: x[0], reverse=True)
    top_targets = targets[:TARGET_COUNT]

    # Write output as an artifact in the brain folder
    brain_dir = r"C:\Users\R5 5600 GT\.gemini\antigravity\brain\a2f35421-cc3d-4788-87c3-690b86720784"
    out_path = os.path.join(brain_dir, OUTPUT_FILE)
    
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("# HardPoint Grid - Initial Outreach Campaign\n\n")
        f.write("Here are the personalized emails for your highest-scoring targets. Attach the `hardpoint_technical_blueprint.md` (or save it as a PDF) to each of these.\n\n")
        
        for score, row in top_targets:
            email_text = generate_email(
                row.get("name", "Company"),
                row.get("energy_category", "general"),
                row.get("tagline", ""),
                row.get("description", "")
            )
            f.write(email_text)

    print(f"Successfully generated outreach campaign for top {len(top_targets)} targets in {out_path}")

if __name__ == "__main__":
    main()
