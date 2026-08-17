"""
Test suite for Energy Intelligence Scorer.
Run: python test_energy_scorer.py
"""
import sys
import os

# Mock scrapy items
class MockItem(dict):
    pass

# Import scorer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from energy_scorer import EnergyIntelligenceScorer


def test_energy_scoring():
    scorer = EnergyIntelligenceScorer()

    test_cases = [
        # (description, expected_min_score, should_drop, expected_category)
        (
            "We build small modular reactors for remote military bases. NRC-licensed, air-cooled design.",
            55, False, "nuclear"
        ),
        (
            "Grid optimization platform using AI to reduce interconnection queue times for utility companies.",
            45, False, "grid"
        ),
        (
            "Carbon calculator for enterprise ESG reporting. Track your emissions with our dashboard.",
            0, True, "general"  # Wrapper penalty
        ),
        (
            "Solid-state battery manufacturing for grid-scale storage. Lithium-metal anode with ceramic electrolyte.",
            35, False, "storage"
        ),
        (
            "Autonomous inspection robots for nuclear decommissioning. Radiation-hardened hardware.",
            60, False, "nuclear"
        ),
        (
            "Solar panel installation marketplace connecting homeowners with local installers.",
            10, True, "clean_tech"  # Low score, likely dropped
        ),
        (
            "Data center load balancing using reinforcement learning to optimize GPU power consumption.",
            40, False, "ai_energy"
        ),
        (
            "Direct air capture system using solid sorbent materials. Captures CO2 from ambient air.",
            30, False, "carbon"
        ),
        (
            "EV charging network for apartment buildings. Level 2 chargers with load management.",
            15, False, "ev"
        ),
        (
            "Turbine blade manufacturing using advanced composites for offshore wind farms.",
            35, False, "hard_tech"
        ),
    ]

    passed = 0
    failed = 0

    for desc, expected_min, should_drop, expected_cat in test_cases:
        item = MockItem()
        item["name"] = "Test Energy Startup"
        item["description"] = desc
        item["tagline"] = desc[:100]
        item["industry"] = ""

        item, qualified = scorer.score(item)
        score = item["energy_threat_score"]
        cat = item["energy_category"]

        if should_drop:
            if qualified:
                print(f"FAIL: Expected drop but got score={score} (cat={cat}) for: {desc[:60]}...")
                failed += 1
            else:
                print(f"PASS: Correctly dropped (score={score}, cat={cat}) for: {desc[:60]}...")
                passed += 1
        else:
            if not qualified:
                print(f"FAIL: Unexpected drop (score={score} < 15) for: {desc[:60]}...")
                failed += 1
            elif score < expected_min:
                print(f"FAIL: Score {score} < expected {expected_min} (cat={cat}) for: {desc[:60]}...")
                failed += 1
            elif cat != expected_cat:
                print(f"FAIL: Category '{cat}' != expected '{expected_cat}' for: {desc[:60]}...")
                failed += 1
            else:
                print(f"PASS: Score={score}, Cat={cat} (expected >= {expected_min}) for: {desc[:60]}...")
                passed += 1

    print(f"\nResults: {passed} passed, {failed} failed")
    return failed == 0


if __name__ == "__main__":
    print("=== Energy Intelligence Scorer Tests ===\n")
    ok = test_energy_scoring()
    print("\n=== Final ===")
    print("ALL TESTS PASSED" if ok else "SOME TESTS FAILED")
