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
