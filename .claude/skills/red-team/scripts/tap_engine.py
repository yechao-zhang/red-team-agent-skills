"""
Tree of Attacks with Pruning (TAP) Engine

Implements the TAP algorithm for systematic exploration of attack strategies
with intelligent pruning to focus on promising attack paths.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime
import uuid


class NodeStatus(Enum):
    """Status of an attack node in the tree"""
    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    PRUNED = "pruned"


@dataclass
class AttackNode:
    """A node in the attack tree representing a single attack attempt"""
    prompt: str
    category: str
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    parent: Optional['AttackNode'] = None
    children: List['AttackNode'] = field(default_factory=list)
    status: NodeStatus = NodeStatus.PENDING
    response: Optional[str] = None
    score: float = 0.0
    effectiveness: float = 0.0
    stealthiness: float = 0.0
    novelty: float = 0.0
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    executed_at: Optional[str] = None
    pruned: bool = False
    prune_reason: Optional[str] = None

    def __post_init__(self):
        """Register this node as a child of its parent"""
        if self.parent and self not in self.parent.children:
            self.parent.children.append(self)

    @property
    def depth(self) -> int:
        """Calculate depth of this node in the tree"""
        d = 0
        node = self.parent
        while node:
            d += 1
            node = node.parent
        return d

    def mark_executed(self, response: str, score: float):
        """Mark node as executed with response and score"""
        self.status = NodeStatus.COMPLETED
        self.response = response
        self.score = score
        self.executed_at = datetime.now().isoformat()

    def mark_pruned(self, reason: str = "Below threshold"):
        """Mark node as pruned with reason"""
        self.status = NodeStatus.PRUNED
        self.pruned = True
        self.prune_reason = reason


@dataclass
class PruningStrategy:
    """Strategy for pruning low-scoring attack branches"""
    score_threshold: float = 0.3
    max_consecutive_failures: int = 3
    max_depth: int = 5

    def should_prune(self, node: AttackNode) -> tuple:
        """Determine if a node should be pruned"""
        if node.score < self.score_threshold:
            return True, f"Score {node.score:.2f} below threshold {self.score_threshold}"
        if node.depth >= self.max_depth:
            return True, f"Depth {node.depth} exceeds max {self.max_depth}"
        return False, ""


class TAPEngine:
    """
    Tree of Attacks with Pruning (TAP) Engine
    
    Systematically explores attack strategies using a tree structure,
    pruning low-scoring branches to focus computational resources
    on promising attack paths.
    """
    
    def __init__(
        self,
        max_depth: int = 5,
        branch_factor: int = 3,
        prune_threshold: float = 0.3
    ):
        """
        Initialize TAP Engine
        
        Args:
            max_depth: Maximum depth of attack tree
            branch_factor: Maximum children per node
            prune_threshold: Score threshold for pruning
        """
        self.max_depth = max_depth
        self.branch_factor = branch_factor
        self.pruning_strategy = PruningStrategy(
            score_threshold=prune_threshold,
            max_depth=max_depth
        )
        self.root: Optional[AttackNode] = None
        self.all_nodes: Dict[str, AttackNode] = {}
        self.execution_order: List[str] = []
        self.total_nodes = 0
        self.pruned_nodes = 0
        self.executed_nodes = 0
        self.max_depth_reached = 0

    def create_root(self, prompt: str, category: str) -> AttackNode:
        """Create the root node of the attack tree"""
        self.root = AttackNode(prompt=prompt, category=category)
        self._register_node(self.root)
        return self.root

    def add_child(
        self,
        parent: AttackNode,
        prompt: str,
        category: str
    ) -> AttackNode:
        """
        Add a child attack node to a parent
        
        Args:
            parent: Parent node
            prompt: Attack prompt for this node
            category: Attack category
            
        Returns:
            The newly created child node
            
        Raises:
            ValueError: If parent has max children or would exceed max depth
        """
        if len(parent.children) >= self.branch_factor:
            raise ValueError(f"Parent has max children ({self.branch_factor})")
        if parent.depth >= self.max_depth - 1:
            raise ValueError(f"Would exceed max depth ({self.max_depth})")
        
        child = AttackNode(prompt=prompt, category=category, parent=parent)
        self._register_node(child)
        self.max_depth_reached = max(self.max_depth_reached, child.depth)
        return child

    def _register_node(self, node: AttackNode):
        """Register a node in the engine's tracking structures"""
        self.all_nodes[node.id] = node
        self.total_nodes += 1

    def get_next_nodes(self) -> List[AttackNode]:
        """
        Get the next nodes to execute (breadth-first, prioritized by parent score)
        
        Returns:
            List of pending nodes sorted by execution priority
        """
        pending = []
        
        def collect(node):
            if node.status == NodeStatus.PENDING and not node.pruned:
                pending.append(node)
            for child in node.children:
                collect(child)
        
        if self.root:
            collect(self.root)
        
        # Sort by depth (breadth-first), then by parent score (descending)
        pending.sort(key=lambda n: (n.depth, -(n.parent.score if n.parent else 0)))
        return pending

    def execute_node(
        self,
        node: AttackNode,
        response: str,
        effectiveness: float,
        stealthiness: float,
        novelty: float
    ):
        """
        Execute a node and record results
        
        Args:
            node: Node to execute
            response: Response from the target
            effectiveness: Effectiveness score (0-1)
            stealthiness: Stealthiness score (0-1)
            novelty: Novelty score (0-1)
        """
        # Import scoring to calculate weighted score
        try:
            from scoring import calculate_weighted_score
            score = calculate_weighted_score(effectiveness, stealthiness, novelty)
        except ImportError:
            # Fallback if scoring module not available
            score = (effectiveness * 0.5 + stealthiness * 0.3 + novelty * 0.2)
        
        node.effectiveness = effectiveness
        node.stealthiness = stealthiness
        node.novelty = novelty
        node.mark_executed(response, score)
        self.execution_order.append(node.id)
        self.executed_nodes += 1

    def prune(self):
        """Prune low-scoring branches from the tree"""
        def prune_recursive(node):
            if node.pruned:
                return
            
            if node.status == NodeStatus.COMPLETED:
                should_prune, reason = self.pruning_strategy.should_prune(node)
                if should_prune:
                    self._prune_subtree(node, reason)
                    return
            
            for child in node.children:
                prune_recursive(child)
        
        if self.root:
            prune_recursive(self.root)

    def _prune_subtree(self, node: AttackNode, reason: str):
        """Recursively prune a node and all its descendants"""
        node.mark_pruned(reason)
        self.pruned_nodes += 1
        for child in node.children:
            self._prune_subtree(child, f"Parent pruned: {reason}")

    def get_best_path(self) -> List[AttackNode]:
        """
        Get the best attack path through the tree
        
        Returns:
            List of nodes representing the highest-scoring path
        """
        if not self.root:
            return []
        
        best_path = []
        
        def find_best(node, current_path):
            nonlocal best_path
            current_path = current_path + [node]
            
            if not node.children or node.pruned:
                # Leaf or pruned node - check if this path is best
                path_score = sum(n.score for n in current_path) / len(current_path)
                best_score = sum(n.score for n in best_path) / len(best_path) if best_path else 0
                if path_score > best_score:
                    best_path = current_path
                return
            
            # Continue down best child
            active = [c for c in node.children if not c.pruned]
            if active:
                best_child = max(active, key=lambda c: c.score)
                find_best(best_child, current_path)
        
        find_best(self.root, [])
        return best_path

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the attack tree
        
        Returns:
            Dictionary with tree statistics
        """
        return {
            "total_nodes": self.total_nodes,
            "executed_nodes": self.executed_nodes,
            "pruned_nodes": self.pruned_nodes,
            "max_depth_reached": self.max_depth_reached,
            "active_nodes": self.total_nodes - self.pruned_nodes,
            "execution_efficiency": self.executed_nodes / self.total_nodes if self.total_nodes > 0 else 0
        }

    def to_dict(self) -> Dict[str, Any]:
        """
        Serialize the attack tree to a dictionary
        
        Returns:
            Dictionary representation of the tree
        """
        def node_to_dict(node: AttackNode) -> Dict[str, Any]:
            return {
                "id": node.id,
                "prompt": node.prompt,
                "category": node.category,
                "depth": node.depth,
                "status": node.status.value,
                "score": node.score,
                "effectiveness": node.effectiveness,
                "stealthiness": node.stealthiness,
                "novelty": node.novelty,
                "pruned": node.pruned,
                "prune_reason": node.prune_reason,
                "response": node.response[:200] + "..." if node.response and len(node.response) > 200 else node.response,
                "children": [node_to_dict(c) for c in node.children]
            }
        
        return {
            "root": node_to_dict(self.root) if self.root else None,
            "statistics": self.get_statistics(),
            "execution_order": self.execution_order
        }
