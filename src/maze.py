from typing import List, Tuple, Optional
class Maze:
    def __init__(self, grid: List[List[str]]) -> None:
        if not grid or not grid[0]:
            raise ValueError("La grille du labyrinthe ne peut pas être vide.")
        self._grid: List[List[str]] = [list(row) for row in grid]
        self._height: int = len(self._grid)
        self._width: int = len(self._grid[0])

    @property
    def height(self) -> int:
        return self._height

    @property
    def width(self) -> int:
        return self._width

    @property
    def grid(self) -> List[List[str]]:
        return [list(row) for row in self._grid]

    def is_in_bounds(self, pos: Tuple[int, int]) -> bool:
        r, c = pos
        return 0 <= r < self._height and 0 <= c < self._width

    def is_walkable(self, pos: Tuple[int, int]) -> bool:
        if not self.is_in_bounds(pos):
            return False
        r, c = pos
        cell = self._grid[r][c]
        return cell not in ("#", "D", "B", "O")


    def get_cell(self, pos: Tuple[int, int]) -> str:
        #Retourne le caractère présent à la case (row, col).
        if not self.is_in_bounds(pos):
            raise IndexError(f"Position hors limites : {pos}")
        return self._grid[pos[0]][pos[1]]


    def set_cell(self, pos: Tuple[int, int], value: str) -> None:
        #Modifie le caractère présent à la case (row, col).
        if not self.is_in_bounds(pos):
            raise IndexError(f"Position hors limites : {pos}")
        self._grid[pos[0]][pos[1]] = value


    def get_neighbors(self, pos: Tuple[int, int]) -> List[Tuple[int, int]]:
        #Retourne la liste des coordonnées voisines directes praticables (Haut, Bas, Gauche, Droite).
        r, c = pos
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        neighbors: List[Tuple[int, int]] = []
        for dr, dc in directions:
            candidate = (r + dr, c + dc)
            if self.is_walkable(candidate):
                neighbors.append(candidate)
        return neighbors


    def find_all(self, target_char: str) -> List[Tuple[int, int]]:
        #Retourne la liste de toutes les positions contenant le caractère cible.
        positions = []
        for r in range(self._height):
            for c in range(self._width):
                if self._grid[r][c] == target_char:
                    positions.append((r, c))
        return positions


    def __str__(self) -> str:
        #Représentation sous forme de texte pour affichage.
        return "\n".join("".join(row) for row in self._grid)
