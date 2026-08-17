"""
Test suite for HardPoint Recon pipelines.
Run: python test_pipelines.py
"""
from hardpoint_recon.pipelines import HardPointScorePipeline, DuplicateFilterPipeline
from hardpoint_recon.items import StartupItem


def test_hardpoint_scoring():
    pipeline = HardPointScorePipeline()

    test_cases = [
        # (description, expected_min_score, should_drop)
        (
            "We build privacy-first AI for healthcare compliance with on-premise LLM inference. HIPAA certified.",
            80, False
        ),
        (
            "A ChatGPT wrapper for writing emails. Powered by OpenAI API.",
            0, True  # Should drop (wrapper penalty)
        ),
        (
            "Computer vision platform for defense contractors. Air-gapped deployments. GDPR compliant.",
            70, False
        ),
        (
            "Generic SaaS productivity tool with AI features.",
            0, True  # Should drop (low score)
        ),
        (
            "EdTech AI with FERPA compliance and local edge compute for schools.",
            60, False
        ),
    ]

    passed = 0
    failed = 0

    for desc, expected_min, should_drop in test_cases:
        item = StartupItem()
        item["name"] = "Test Startup"
        item["description"] = desc
        item["tagline"] = desc[:100]
        item["industry"] = ""

        try:
            result = pipeline.process_item(item, None)
            score = result["hardpoint_score"]

            if should_drop:
                print(f"FAIL: Expected drop but got score={score} for: {desc[:60]}...")
                failed += 1
            elif score < expected_min:
                print(f"FAIL: Score {score} < expected {expected_min} for: {desc[:60]}...")
                failed += 1
            else:
                print(f"PASS: Score={score} (expected >= {expected_min}) for: {desc[:60]}...")
                passed += 1

        except Exception as e:
            if should_drop:
                print(f"PASS: Correctly dropped for: {desc[:60]}...")
                passed += 1
            else:
                print(f"FAIL: Unexpected drop for: {desc[:60]}... Error: {e}")
                failed += 1

    print(f"\nResults: {passed} passed, {failed} failed")
    return failed == 0


def test_duplicate_filter():
    pipeline = DuplicateFilterPipeline()

    item1 = StartupItem()
    item1["name"] = "Acme AI"
    item1["domain"] = "acme.ai"

    item2 = StartupItem()
    item2["name"] = "Acme AI"
    item2["domain"] = "acme.ai"

    item3 = StartupItem()
    item3["name"] = "Beta AI"
    item3["domain"] = "beta.ai"

    try:
        pipeline.process_item(item1, None)
        pipeline.process_item(item2, None)
        print("FAIL: Duplicate not dropped")
        return False
    except:
        print("PASS: Duplicate correctly dropped")

    try:
        pipeline.process_item(item3, None)
        print("PASS: Unique item accepted")
        return True
    except:
        print("FAIL: Unique item incorrectly dropped")
        return False


if __name__ == "__main__":
    print("=== HardPoint Recon Pipeline Tests ===\n")

    print("--- Scoring Tests ---")
    scoring_ok = test_hardpoint_scoring()

    print("\n--- Duplicate Filter Tests ---")
    dup_ok = test_duplicate_filter()

    print("\n=== Final Result ===")
    if scoring_ok and dup_ok:
        print("ALL TESTS PASSED ✓")
    else:
        print("SOME TESTS FAILED ✗")
