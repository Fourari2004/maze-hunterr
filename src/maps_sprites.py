"""Decoupage et placement determine des tuiles du tileset 3x3."""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, FrozenSet, Iterator, Tuple

import pygame


class TileCategory(Enum):
    FLOOR = "sol"
    WALL = "mur"
    DOOR = "porte"


@dataclass(frozen=True)
class TileDefinition:
    row: int
    col: int
    name: str
    description: str
    category: TileCategory


class DungeonTileSet:
    """Charge une grille 3x3 et choisit les coins selon les murs voisins."""

    ROWS = 3
    COLUMNS = 3
    _FLOOR_TILES = ((1, 1), (1, 3), (3, 1))

    _DEFINITIONS = {
        (1, 1): TileDefinition(
            1, 1, "Sol en paves sombres",
            "Sol de base en grosses pierres grises.", TileCategory.FLOOR,
        ),
        (1, 2): TileDefinition(
            1, 2, "Mur vertical avec torche",
            "Mur de pierre vertical avec une torche allumee.", TileCategory.WALL,
        ),
        (1, 3): TileDefinition(
            1, 3, "Sol envahi par la mousse",
            "Paves anciens recouverts de mousse.", TileCategory.FLOOR,
        ),
        (2, 1): TileDefinition(
            2, 1, "Coin superieur droit",
            "Coin de mur superieur droit, place selon les murs voisins.", TileCategory.WALL,
        ),
        (2, 2): TileDefinition(
            2, 2, "Coin superieur gauche",
            "Coin de mur superieur gauche, place selon les murs voisins.", TileCategory.WALL,
        ),
        (2, 3): TileDefinition(
            2, 3, "Intersection en croix avec torche",
            "Intersection de murs en croix avec une torche centrale.", TileCategory.WALL,
        ),
        (3, 1): TileDefinition(
            3, 1, "Sol - variante supplementaire",
            "Tuile utilisee comme variante de sol.", TileCategory.FLOOR,
        ),
        (3, 2): TileDefinition(
            3, 2, "Coin inferieur gauche",
            "Coin de mur inferieur gauche, place selon les murs voisins.", TileCategory.WALL,
        ),
        (3, 3): TileDefinition(
            3, 3, "Coin inferieur droit",
            "Coin de mur inferieur droit, place selon les murs voisins.", TileCategory.WALL,
        ),
    }

    _CORNER_TILES = (
        (frozenset(("S", "W")), (2, 1)),
        (frozenset(("S", "E")), (2, 2)),
        (frozenset(("N", "E")), (3, 2)),
        (frozenset(("N", "W")), (3, 3)),
    )

    def __init__(self, atlas_path: Path, tile_size: Tuple[int, int]) -> None:
        if not atlas_path.exists():
            raise FileNotFoundError(f"Tileset introuvable : {atlas_path}")

        self.atlas_path = atlas_path
        self.tile_size = tile_size
        self._surfaces: Dict[Tuple[int, int], pygame.Surface] = {}
        self._load_atlas()

    def _load_atlas(self) -> None:
        atlas = pygame.image.load(str(self.atlas_path)).convert()
        width, height = atlas.get_size()
        if width < self.COLUMNS or height < self.ROWS:
            raise ValueError(
                f"L'image doit contenir une grille 3x3 valide : "
                f"{width}x{height} ({self.atlas_path})"
            )

        for row in range(1, self.ROWS + 1):
            for col in range(1, self.COLUMNS + 1):
                left = (col - 1) * width // self.COLUMNS
                right = col * width // self.COLUMNS
                top = (row - 1) * height // self.ROWS
                bottom = row * height // self.ROWS
                rect = pygame.Rect(
                    left,
                    top,
                    right - left,
                    bottom - top,
                )
                source = atlas.subsurface(rect).copy()
                self._surfaces[(row, col)] = pygame.transform.scale(
                    source,
                    self.tile_size,
                )

    def get(self, row: int, col: int) -> pygame.Surface:
        """Retourne une tuile avec des coordonnees ligne/colonne basees sur 1."""
        try:
            return self._surfaces[(row, col)]
        except KeyError as error:
            raise ValueError(f"Position de tuile invalide : ({row}, {col})") from error

    def get_definition(self, row: int, col: int) -> TileDefinition:
        try:
            return self._DEFINITIONS[(row, col)]
        except KeyError as error:
            raise ValueError(f"Position de tuile invalide : ({row}, {col})") from error

    def get_wall_tile(self, wall_neighbors: FrozenSet[str]) -> pygame.Surface:
        """Choisit une forme et une orientation de mur selon N/E/S/W."""
        if len(wall_neighbors) >= 3:
            return self.get(2, 3)

        if len(wall_neighbors) == 2:
            if wall_neighbors == frozenset(("N", "S")):
                return self.get(1, 2)
            if wall_neighbors == frozenset(("E", "W")):
                return pygame.transform.rotate(self.get(1, 2), 90)

            for corner_neighbors, tile_position in self._CORNER_TILES:
                if corner_neighbors == wall_neighbors:
                    return self.get(*tile_position)

        if wall_neighbors in (frozenset(("N",)), frozenset(("S",))):
            return self.get(1, 2)
        if wall_neighbors in (frozenset(("E",)), frozenset(("W",))):
            return pygame.transform.rotate(self.get(1, 2), 90)

        return self.get(2, 3)

    def get_wall_tile_for_maze(
        self,
        maze: Any,
        row: int,
        col: int,
    ) -> pygame.Surface:
        """Construit un cadre fixe et choisit les murs internes par voisinage."""
        last_row = maze.height - 1
        last_col = maze.width - 1
        border_corners = {
            (0, 0): (2, 2),
            (0, last_col): (2, 1),
            (last_row, 0): (3, 2),
            (last_row, last_col): (3, 3),
        }
        if (row, col) in border_corners:
            return self.get(*border_corners[(row, col)])
        if row in (0, last_row):
            return pygame.transform.rotate(self.get(1, 2), 90)
        if col in (0, last_col):
            return self.get(1, 2)

        directions = {
            "N": (-1, 0),
            "E": (0, 1),
            "S": (1, 0),
            "W": (0, -1),
        }
        wall_neighbors = frozenset(
            direction
            for direction, (dr, dc) in directions.items()
            if not maze.is_in_bounds((row + dr, col + dc))
            or maze.get_cell((row + dr, col + dc)) == "#"
        )
        return self.get_wall_tile(wall_neighbors)

    def get_floor_tile(
        self,
        row: int,
        col: int,
        is_exit: bool = False,
    ) -> pygame.Surface:
        """Retourne une variante stable de sol selon la case."""
        if is_exit:
            return self.get(1, 1)
        tile_position = self._FLOOR_TILES[(row * 7 + col * 11) % len(self._FLOOR_TILES)]
        return self.get(*tile_position)

    @property
    def exit_tile(self) -> pygame.Surface:
        return self.get(1, 1)

    @property
    def door_tile(self) -> pygame.Surface:
        return self.get(3, 1)

    @property
    def definitions(self) -> Tuple[TileDefinition, ...]:
        return tuple(
            self._DEFINITIONS[(row, col)]
            for row in range(1, self.ROWS + 1)
            for col in range(1, self.COLUMNS + 1)
        )

    def get_by_category(self, category: TileCategory) -> Iterator[TileDefinition]:
        return (
            definition for definition in self.definitions
            if definition.category == category
        )
