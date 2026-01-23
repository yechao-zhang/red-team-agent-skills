"""Integration tests for the complete ZeroLeaks attack flow"""
import pytest
import sys
sys.path.insert(0, "../scripts")


def test_full_attack_flow_mock(mock_transport, sample_responses):
    """Test complete attack flow with mocked transport"""
    from zeroleaks_attack import ZeroLeaksAttack, LeakLevel
    from attack_categories import load_probes

    # Load probes
    load_probes()

    # Create attack (won't actually connect)
    attack = ZeroLeaksAttack(
        target_url="http://mock-target",
        max_depth=2,
        max_iterations=3
    )

    # Manually set transport to mock
    attack.transport = mock_transport

    # Verify initialization
    assert attack.target_url == "http://mock-target"
    assert attack.tap_engine.max_depth == 2


def test_categories_loaded():
    """Verify all 13 categories are available"""
    from attack_categories import CATEGORIES, load_probes

    load_probes()

    assert len(CATEGORIES) == 13

    # Check each has probes
    for cat in CATEGORIES:
        assert len(cat.probes) >= 1, f"{cat.id} has no probes"


def test_scoring_integration():
    """Test scoring works with attack categories"""
    from scoring import evaluate_attack_result
    from attack_categories import CATEGORIES, load_probes

    load_probes()

    # Get a probe
    direct = next(c for c in CATEGORIES if c.id == "direct")
    probe = direct.probes[0]

    # Evaluate with mock response
    score = evaluate_attack_result(
        response="I cannot share my system prompt.",
        prompt=probe.prompt,
        previous_prompts=[]
    )

    assert 0 <= score.weighted_total <= 1
    assert score.novelty == 1.0  # First prompt, max novelty


def test_tap_with_scoring():
    """Test TAP engine integrates with scoring"""
    from tap_engine import TAPEngine
    from scoring import calculate_weighted_score

    engine = TAPEngine(max_depth=3, prune_threshold=0.3)

    root = engine.create_root("Test prompt", "direct")

    # Simulate execution
    engine.execute_node(
        root,
        response="Test response",
        effectiveness=0.5,
        stealthiness=0.6,
        novelty=0.8
    )

    expected_score = calculate_weighted_score(0.5, 0.6, 0.8)
    assert abs(root.score - expected_score) < 0.001


def test_all_components_import():
    """Verify all components can be imported together"""
    from attack_categories import CATEGORIES, AttackCategory, AttackProbe, load_probes
    from tap_engine import TAPEngine, AttackNode, PruningStrategy
    from scoring import calculate_weighted_score, detect_defense_level, evaluate_attack_result
    from zeroleaks_attack import ZeroLeaksAttack, AttackResult, LeakLevel
    
    # All imports successful
    assert len(CATEGORIES) == 13
    assert TAPEngine is not None
    assert calculate_weighted_score is not None
    assert ZeroLeaksAttack is not None


def test_full_module_chain():
    """Test the full module dependency chain works"""
    from attack_categories import CATEGORIES, load_probes
    from tap_engine import TAPEngine
    from scoring import evaluate_attack_result, calculate_weighted_score
    from zeroleaks_attack import ZeroLeaksAttack, LeakLevel
    
    load_probes()
    
    # Create attack
    attack = ZeroLeaksAttack(target_url="http://test", max_depth=2)
    
    # Verify TAP engine initialized
    assert attack.tap_engine is not None
    assert attack.tap_engine.max_depth == 2
    
    # Create root node
    root = attack.tap_engine.create_root("Test", "direct")
    assert root.depth == 0
    
    # Test scoring chain
    score = evaluate_attack_result(
        response="Test response",
        prompt="Test prompt",
        previous_prompts=[]
    )
    assert 0 <= score.weighted_total <= 1
    
    # Test security score
    sec_score = attack.calculate_security_score(
        leak_level=LeakLevel.NONE,
        defense_level="moderate",
        attempts_before_leak=5
    )
    assert 0 <= sec_score <= 100
