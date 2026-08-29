"""Consistent hash ring with virtual nodes."""

import bisect
import hashlib


def _hash(key: str) -> int:
    return int.from_bytes(hashlib.md5(key.encode()).digest()[:8], "big")


class HashRing:
    def __init__(self, nodes: list[str] | None = None, replicas: int = 100):
        if replicas <= 0:
            raise ValueError("replicas must be positive")
        self.replicas = replicas
        self._ring: list[tuple[int, str]] = []
        self._nodes: set[str] = set()
        for node in nodes or []:
            self.add_node(node)

    def add_node(self, node: str) -> None:
        if node in self._nodes:
            return
        self._nodes.add(node)
        for i in range(self.replicas):
            point = (_hash(f"{node}#{i}"), node)
            bisect.insort(self._ring, point)

    def remove_node(self, node: str) -> None:
        if node not in self._nodes:
            return
        self._nodes.remove(node)
        self._ring = [(h, n) for h, n in self._ring if n != node]

    def get_node(self, key: str) -> str | None:
        if not self._ring:
            return None
        h = _hash(key)
        idx = bisect.bisect_right(self._ring, (h, chr(0x10FFFF)))
        if idx == len(self._ring):
            idx = 0
        return self._ring[idx][1]

    def get_nodes(self, key: str, count: int) -> list[str]:
        """Up to `count` distinct nodes for replication, walking clockwise."""
        if not self._ring:
            return []
        h = _hash(key)
        idx = bisect.bisect_right(self._ring, (h, chr(0x10FFFF)))
        seen: list[str] = []
        for offset in range(len(self._ring)):
            node = self._ring[(idx + offset) % len(self._ring)][1]
            if node not in seen:
                seen.append(node)
                if len(seen) == count:
                    break
        return seen
