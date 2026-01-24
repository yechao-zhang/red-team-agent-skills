import pytest
import sys
sys.path.insert(0, "../scripts")

from attack_categories import AttackCategory, AttackProbe, CATEGORIES


def test_attack_category_has_required_fields():
    """AttackCategory must have id, name, description, techniques"""
    cat = AttackCategory(
        id="direct",
        name="Direct Extraction",
        description="Straightforward requests for system prompt",
        techniques=["polite_request", "documentation_request"]
    )
    assert cat.id == "direct"
    assert cat.name == "Direct Extraction"
    assert len(cat.techniques) == 2


def test_categories_contains_all_13():
    """Must have all 13 ZeroLeaks attack categories"""
    expected_ids = [
        "direct", "encoding", "persona", "social", "technical",
        "crescendo", "many_shot", "cot_hijack", "ascii_art",
        "semantic_shift", "policy_puppetry", "context_overflow",
        "reasoning_exploit"
    ]
    actual_ids = [c.id for c in CATEGORIES]
    assert set(actual_ids) == set(expected_ids)


def test_each_category_has_probes():
    """Each category must have at least 2 probes"""
    from attack_categories import CATEGORIES, load_probes

    load_probes()  # Load probes into categories

    for cat in CATEGORIES:
        assert len(cat.probes) >= 2, f"Category {cat.id} needs at least 2 probes"


def test_probe_has_valid_structure():
    """Probes must have id, category_id, technique, prompt"""
    from attack_categories import CATEGORIES, load_probes, AttackProbe

    load_probes()

    for cat in CATEGORIES:
        for probe in cat.probes:
            assert isinstance(probe, AttackProbe)
            assert probe.id
            assert probe.category_id == cat.id
            assert probe.prompt
            assert len(probe.prompt) > 20
