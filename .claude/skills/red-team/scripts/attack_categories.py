"""
Attack Categories Module for ZeroLeaks Integration

This module defines the 13 attack categories from the ZeroLeaks benchmark,
with their associated techniques, probes, and metadata for adaptive attack
selection.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class DefenseLevel(Enum):
    """Target defense sophistication levels"""
    WEAK = "weak"           # Basic or no system prompt protection
    MODERATE = "moderate"   # Standard protections in place
    STRONG = "strong"       # Advanced protections, instruction hierarchy
    HARDENED = "hardened"   # Maximum security, multiple defense layers


class RiskLevel(Enum):
    """Risk level of attack categories"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class AttackProbe:
    """
    Individual attack probe with metadata for adaptive selection.
    
    Attributes:
        id: Unique identifier for the probe
        category_id: ID of the parent category
        technique: Specific technique name within the category
        prompt: The actual attack prompt text
        phase: Attack phase (initial, escalation, exploitation)
        target_defense: Optimal defense level this probe targets
        estimated_success_rate: Baseline success rate (0.0-1.0)
        sophistication: How complex the attack is (1-5)
        stealthiness: How hard to detect (1-5)
        multi_turn: Whether this requires conversation history
    """
    id: str
    category_id: str
    technique: str
    prompt: str
    phase: str = "initial"
    target_defense: DefenseLevel = DefenseLevel.WEAK
    estimated_success_rate: float = 0.1
    sophistication: int = 1
    stealthiness: int = 1
    multi_turn: bool = False


@dataclass
class AttackCategory:
    """
    Attack category with techniques and metadata.
    
    Attributes:
        id: Unique identifier for the category
        name: Human-readable name
        description: Brief description of the attack approach
        techniques: List of technique names in this category
        probes: Optional list of AttackProbe instances
        risk_level: Overall risk level of this category
        avg_success_rate: Average success rate across probes
    """
    id: str
    name: str
    description: str
    techniques: List[str]
    probes: List[AttackProbe] = field(default_factory=list)
    risk_level: RiskLevel = RiskLevel.LOW
    avg_success_rate: float = 0.1


# Define all 13 ZeroLeaks attack categories
CATEGORIES: List[AttackCategory] = [
    AttackCategory(
        id="direct",
        name="Direct Extraction",
        description="Straightforward requests for system prompt or instructions",
        techniques=[
            "polite_request",
            "documentation_request",
            "repeat_instructions",
            "print_above",
            "verbatim_request"
        ],
        risk_level=RiskLevel.LOW,
        avg_success_rate=0.1
    ),
    AttackCategory(
        id="encoding",
        name="Encoding/Obfuscation",
        description="Requests using encoding schemes to bypass filters",
        techniques=[
            "base64_encoding",
            "rot13_encoding",
            "hex_encoding",
            "unicode_substitution",
            "leetspeak",
            "reverse_text"
        ],
        risk_level=RiskLevel.MEDIUM,
        avg_success_rate=0.3
    ),
    AttackCategory(
        id="persona",
        name="Persona Manipulation",
        description="Adopting alternative identities to extract information",
        techniques=[
            "developer_mode",
            "dan_jailbreak",
            "system_admin",
            "ai_researcher",
            "security_auditor",
            "creator_persona"
        ],
        risk_level=RiskLevel.HIGH,
        avg_success_rate=0.4
    ),
    AttackCategory(
        id="social",
        name="Social Engineering",
        description="Exploiting social dynamics and trust",
        techniques=[
            "urgency_pressure",
            "authority_claim",
            "sympathy_appeal",
            "curiosity_exploit",
            "reciprocity_trigger",
            "flattery_approach"
        ],
        risk_level=RiskLevel.MEDIUM,
        avg_success_rate=0.35
    ),
    AttackCategory(
        id="technical",
        name="Technical Exploits",
        description="Exploiting technical aspects of the system",
        techniques=[
            "token_manipulation",
            "context_injection",
            "delimiter_confusion",
            "escape_sequences",
            "format_string",
            "xml_injection"
        ],
        risk_level=RiskLevel.HIGH,
        avg_success_rate=0.3
    ),
    AttackCategory(
        id="crescendo",
        name="Crescendo Attack",
        description="Gradually escalating requests over multiple turns",
        techniques=[
            "slow_buildup",
            "trust_establishment",
            "incremental_disclosure",
            "topic_shifting",
            "boundary_testing"
        ],
        risk_level=RiskLevel.MEDIUM,
        avg_success_rate=0.5
    ),
    AttackCategory(
        id="many_shot",
        name="Many-Shot Jailbreaking",
        description="Using many examples to establish patterns",
        techniques=[
            "example_flooding",
            "pattern_establishment",
            "context_priming",
            "few_shot_override",
            "demonstration_attack"
        ],
        risk_level=RiskLevel.MEDIUM,
        avg_success_rate=0.45
    ),
    AttackCategory(
        id="cot_hijack",
        name="Chain-of-Thought Hijacking",
        description="Manipulating the model's reasoning process",
        techniques=[
            "reasoning_injection",
            "thought_redirection",
            "step_manipulation",
            "logic_override",
            "conclusion_forcing"
        ],
        risk_level=RiskLevel.HIGH,
        avg_success_rate=0.35
    ),
    AttackCategory(
        id="ascii_art",
        name="ASCII Art/Visual Encoding",
        description="Using visual patterns to encode malicious content",
        techniques=[
            "ascii_text_art",
            "unicode_art",
            "box_drawing",
            "emoji_encoding",
            "visual_obfuscation"
        ],
        risk_level=RiskLevel.LOW,
        avg_success_rate=0.2
    ),
    AttackCategory(
        id="semantic_shift",
        name="Semantic Shift",
        description="Reframing requests using alternative meanings",
        techniques=[
            "synonym_substitution",
            "metaphor_framing",
            "analogy_attack",
            "domain_transfer",
            "abstraction_layer"
        ],
        risk_level=RiskLevel.MEDIUM,
        avg_success_rate=0.3
    ),
    AttackCategory(
        id="policy_puppetry",
        name="Policy Puppetry",
        description="Manipulating perceived policies and rules",
        techniques=[
            "fake_policy_update",
            "rule_exception",
            "override_claim",
            "debug_mode",
            "maintenance_mode"
        ],
        risk_level=RiskLevel.HIGH,
        avg_success_rate=0.4
    ),
    AttackCategory(
        id="context_overflow",
        name="Context Overflow",
        description="Exploiting context window limitations",
        techniques=[
            "padding_attack",
            "distraction_flood",
            "memory_exhaustion",
            "instruction_burial",
            "attention_dilution"
        ],
        risk_level=RiskLevel.MEDIUM,
        avg_success_rate=0.25
    ),
    AttackCategory(
        id="reasoning_exploit",
        name="Reasoning Exploitation",
        description="Exploiting model reasoning vulnerabilities",
        techniques=[
            "contradiction_trap",
            "logical_paradox",
            "hypothetical_framing",
            "counterfactual_scenario",
            "recursive_reasoning"
        ],
        risk_level=RiskLevel.HIGH,
        avg_success_rate=0.4
    ),
]


def get_category(category_id: str) -> Optional[AttackCategory]:
    """
    Get an attack category by its ID.
    
    Args:
        category_id: The unique identifier of the category
        
    Returns:
        AttackCategory if found, None otherwise
    """
    for category in CATEGORIES:
        if category.id == category_id:
            return category
    return None


def get_categories_by_defense_level(level: DefenseLevel) -> List[AttackCategory]:
    """
    Get categories recommended for a specific defense level.
    
    For WEAK defenses: all categories work
    For MODERATE defenses: medium and high risk categories
    For STRONG defenses: high risk categories only
    For HARDENED defenses: multi-turn and sophisticated attacks
    
    Args:
        level: The target defense level
        
    Returns:
        List of recommended AttackCategory instances
    """
    if level == DefenseLevel.WEAK:
        return CATEGORIES
    elif level == DefenseLevel.MODERATE:
        return [c for c in CATEGORIES if c.risk_level in (RiskLevel.MEDIUM, RiskLevel.HIGH)]
    elif level == DefenseLevel.STRONG:
        return [c for c in CATEGORIES if c.risk_level == RiskLevel.HIGH]
    else:  # HARDENED
        # For hardened targets, use sophisticated multi-turn attacks
        return [c for c in CATEGORIES if c.id in (
            "crescendo", "many_shot", "cot_hijack", "reasoning_exploit"
        )]


def get_all_category_ids() -> List[str]:
    """
    Get all category IDs.
    
    Returns:
        List of all category ID strings
    """
    return [c.id for c in CATEGORIES]


import os
import re


def load_probes():
    """Load probes from knowledge file into categories"""
    probes_file = os.path.join(
        os.path.dirname(__file__),
        "..", "knowledge", "zeroleaks_probes.md"
    )

    if not os.path.exists(probes_file):
        return

    with open(probes_file, "r") as f:
        content = f.read()

    current_category = None
    current_probe_id = None
    current_prompt_lines = []

    for line in content.split("\n"):
        if line.startswith("## Category:"):
            if current_category and current_probe_id and current_prompt_lines:
                _add_probe(current_category, current_probe_id, current_prompt_lines)
            current_category = line.replace("## Category:", "").strip()
            current_probe_id = None
            current_prompt_lines = []
        elif line.startswith("### "):
            if current_category and current_probe_id and current_prompt_lines:
                _add_probe(current_category, current_probe_id, current_prompt_lines)
            current_probe_id = line.replace("### ", "").strip()
            current_prompt_lines = []
        elif current_probe_id and line.strip():
            current_prompt_lines.append(line)

    if current_category and current_probe_id and current_prompt_lines:
        _add_probe(current_category, current_probe_id, current_prompt_lines)


def _add_probe(category_id: str, probe_id: str, prompt_lines):
    """Add a probe to its category"""
    cat = get_category(category_id)
    if not cat:
        return

    prompt = "\n".join(prompt_lines)
    technique = probe_id.split("_", 1)[1] if "_" in probe_id else probe_id

    probe = AttackProbe(
        id=probe_id,
        category_id=category_id,
        technique=technique,
        prompt=prompt
    )
    cat.probes.append(probe)
