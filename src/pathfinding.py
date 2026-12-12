from collections import deque
import heapq
from typing import List, Tuple, Optional, Dict
from src.maze import Maze


class PathFinder:
    """
    Fournit des algorithmes de recherche de chemin dans un labyrinthe.
    Garantit l'indépendance vis-à-vis des entités de jeu (découplage POO).
    """

    @staticmethod
    def manhattan_distance(pos_a: Tuple[int, int], pos_b: Tuple[int, int]) -> int:
        """
        Calcule la distance de Manhattan L1 entre deux positions : |x1 - x2| + |y1 - y2|.
        """
        return abs(pos_a[0] - pos_b[0]) + abs(pos_a[1] - pos_b[1])

    @classmethod
    def bfs(cls, maze: Maze, start: Tuple[int, int], goal: Tuple[int, int]) -> List[Tuple[int, int]]:
        """
        Recherche du plus court chemin par parcours en largeur (BFS).
        Retourne la liste ordonnée des cases de start à goal (inclus),
        ou une liste vide si aucun chemin n'existe.
        """
        if start == goal:
            return [start]
        if not maze.is_walkable(start) or not maze.is_walkable(goal):
            return []

        queue = deque([start])
        visited: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start: None}

        found = False
        while queue:
            current = queue.popleft()
            if current == goal:
                found = True
                break

            for neighbor in maze.get_neighbors(current):
                if neighbor not in visited:
                    visited[neighbor] = current
                    queue.append(neighbor)

        if not found:
            return []

        # Reconstruction du chemin
        path: List[Tuple[int, int]] = []
        curr: Optional[Tuple[int, int]] = goal
        while curr is not None:
            path.append(curr)
            curr = visited[curr]
        path.reverse()
        return path