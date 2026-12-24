"""Decoupage POO des spritesheets de personnages en grille 4x4."""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, Iterator, Optional, Tuple

import pygame


class CharacterPose(Enum):
    IDLE_DOWN = "idle_face"
    IDLE_UP = "idle_dos"
    IDLE_RIGHT = "idle_profil_droit"
    IDLE_RIGHT_ALT = "idle_profil_droit_variante"
    WALK_DOWN = "marche_face"
    WALK_UP = "marche_dos"
    WALK_RIGHT_1 = "course_droit_etape_1"
    WALK_RIGHT_2 = "course_droit_etape_2"
    ATTACK_DOWN = "attaque_face"
    ATTACK_UP = "attaque_dos"
    ATTACK_RIGHT = "attaque_impact_profil"
    ATTACK_GUARD = "garde_fin_attaque"
    DAMAGE_1 = "degats_hit"
    DAMAGE_2 = "degats_alerte_dos"
    DEATH_SPECIAL = "defaite_coup_special"
    DEATH = "defaite"


@dataclass(frozen=True)
class CharacterFrame:
    row: int
    col: int
    pose: CharacterPose
    name: str
    description: str

    @property
    def grid_position(self) -> Tuple[int, int]:
        """Retourne les indices bases sur 0 (ligne, colonne)."""
        return self.row - 1, self.col - 1


class CharacterSpriteSheet:
    """Charge une image 4x4 et expose ses 16 poses par nom ou par position."""

    ROWS = 4
    COLUMNS = 4

    POSE_NAMES = (
        (
            ("Attente de face", "Posture droite immobile, orientee vers le bas."),
            ("Attente de dos", "Vue arriere du personnage immobile."),
            ("Attente de profil droit", "Posture vigilante orientee vers la droite."),
            ("Attente de profil droit variante", "Variante pour la respiration ou l'animation idle."),
        ),
        (
            ("Marche de face", "Pas avance vers le bas de l'ecran."),
            ("Marche de dos", "Pas avance vers le haut de l'ecran."),
            ("Course de profil droit - etape 1", "Premiere phase de la course vers la droite."),
            ("Course de profil droit - etape 2", "Seconde phase de la foulee vers la droite."),
        ),
        (
            ("Attaque de face", "Mouvement d'attaque vers l'avant."),
            ("Attaque de dos", "Mouvement d'attaque vu de dos."),
            ("Attaque de profil - impact", "Coup puissant horizontal vers le profil."),
            ("Garde - fin d'attaque", "Posture de garde prete a parer."),
        ),
        (
            ("Reception de degats", "Reaction apres avoir subi un impact."),
            ("Alerte de dos", "Reaction soudaine ou alerte vue de dos."),
            ("Coup special", "Position avancee ou coup arme, orientee sur le profil."),
            ("Defaite", "Personnage au sol ou en defaite."),
        ),
    )

    def __init__(
        self,
        image_path: Path,
        frame_size: Tuple[int, int],
    ) -> None:
        if not image_path.exists():
            raise FileNotFoundError(f"Spritesheet introuvable : {image_path}")

        self.image_path = image_path
        self.frame_size = frame_size
        self.frames: list[list[pygame.Surface]] = []
        self._poses: Dict[CharacterPose, CharacterFrame] = {}
        self._surface_by_pose: Dict[CharacterPose, pygame.Surface] = {}
        self._load()

    def _load(self) -> None:
        sheet = pygame.image.load(str(self.image_path)).convert()
        sheet_width, sheet_height = sheet.get_size()
        source_width = sheet_width // self.COLUMNS
        source_height = sheet_height // self.ROWS

        if source_width <= 0 or source_height <= 0:
            raise ValueError(f"Grille 4x4 invalide : {self.image_path}")

        pose_values = tuple(CharacterPose)
        for row in range(self.ROWS):
            frame_row: list[pygame.Surface] = []
            for col in range(self.COLUMNS):
                rect = pygame.Rect(
                    col * source_width,
                    row * source_height,
                    source_width,
                    source_height,
                )
                source = sheet.subsurface(rect).copy()
                surface = self._remove_background(source)
                surface = pygame.transform.scale(surface, self.frame_size)
                frame_row.append(surface)

                pose = pose_values[row * self.COLUMNS + col]
                name, description = self.POSE_NAMES[row][col]
                frame = CharacterFrame(
                    row=row + 1,
                    col=col + 1,
                    pose=pose,
                    name=name,
                    description=description,
                )
                self._poses[pose] = frame
                self._surface_by_pose[pose] = surface
            self.frames.append(frame_row)

    @staticmethod
    def _remove_background(source: pygame.Surface) -> pygame.Surface:
        rgba = pygame.Surface(source.get_size(), pygame.SRCALPHA, 32)
        rgba.blit(source, (0, 0))

        pixels = pygame.surfarray.pixels3d(rgba)
        alpha = pygame.surfarray.pixels_alpha(rgba)
        corner_average = sum(
            (int(pixels[0, 0, channel]) +
             int(pixels[-1, 0, channel]) +
             int(pixels[0, -1, channel]) +
             int(pixels[-1, -1, channel])) / 4
            for channel in range(3)
        ) / 3

        if corner_average > 180:
            mask = (
                (pixels[:, :, 0] >= 225)
                & (pixels[:, :, 1] >= 225)
                & (pixels[:, :, 2] >= 225)
            )
        else:
            mask = (
                (pixels[:, :, 0] <= 35)
                & (pixels[:, :, 1] <= 35)
                & (pixels[:, :, 2] <= 35)
            )
        alpha[mask] = 0
        del pixels, alpha
        return rgba

    def get(self, pose: CharacterPose) -> pygame.Surface:
        return self._surface_by_pose[pose]

    def get_frame(self, row: int, col: int) -> pygame.Surface:
        if not (1 <= row <= self.ROWS and 1 <= col <= self.COLUMNS):
            raise ValueError(f"Position invalide : ({row}, {col})")
        return self.frames[row - 1][col - 1]

    def get_definition(self, pose: CharacterPose) -> CharacterFrame:
        return self._poses[pose]

    def iter_frames(self) -> Iterator[CharacterFrame]:
        for row in range(1, self.ROWS + 1):
            for col in range(1, self.COLUMNS + 1):
                pose = tuple(CharacterPose)[(row - 1) * self.COLUMNS + col - 1]
                yield self._poses[pose]
