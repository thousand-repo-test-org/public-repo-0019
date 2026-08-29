"""Measure key movement when the ring membership changes."""

from .ring import HashRing


def movement_ratio(keys: list[str], before: HashRing, after: HashRing) -> float:
    """Fraction of keys whose owner changed between two ring states."""
    if not keys:
        return 0.0
    moved = sum(1 for k in keys if before.get_node(k) != after.get_node(k))
    return moved / len(keys)


def distribution(keys: list[str], ring: HashRing) -> dict[str, int]:
    counts: dict[str, int] = {}
    for key in keys:
        node = ring.get_node(key)
        if node is not None:
            counts[node] = counts.get(node, 0) + 1
    return counts
