"""
Module : gui_pygame.py
Rôle   : Interface Graphique Arcade Rétro Pygame avec découpage et intégration
         des véritables sprites et écrans générés.
Auteur : Maze Hunter Team
"""

import sys
import os
import time
from pathlib import Path
import pygame
from typing import Dict, List, Tuple, Optional, Any

ROOT_DIR = Path(__file__).resolve().parent
IS_ANDROID = sys.platform == "android" or "ANDROID_ARGUMENT" in os.environ
SOURCE_DIR = ROOT_DIR / "src"
if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

from character_sprites import CharacterPose, CharacterSpriteSheet
from game import Game
from maps_sprites import DungeonTileSet

# Initialisation du moteur Pygame
pygame.init()
pygame.font.init()

# -----------------------------------------------------------------------------
# Configuration Globale de l'Affichage
# -----------------------------------------------------------------------------
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 760
FPS = 60

# Palette Cyberpunk Rétro extraite du Logo
COLOR_BG = (7, 8, 13)
COLOR_WALL = (30, 220, 90)
COLOR_WALL_OUTLINE = (57, 255, 20)
COLOR_WALL_TOP = (92, 255, 208)
COLOR_FLOOR = (12, 16, 26)
COLOR_GRID_LINE = (18, 26, 40)
COLOR_TEXT_NEON = (57, 255, 20)
COLOR_TEXT_ORANGE = (255, 120, 20)
COLOR_TEXT_WHITE = (240, 240, 255)
COLOR_TEXT_GREEN = (110, 255, 80)
ENEMY_MOVE_INTERVAL_MS = 600


# -----------------------------------------------------------------------------
# Gestionnaire d'Assets : Découpage chirurgical des Spritesheets
# -----------------------------------------------------------------------------
class AssetManager:
    """
    Charge et découpe avec précision chirurgicale les véritables spritesheets
    et écrans générés :
      - player_sheet.jpg  : 16 positions (grille 4x4)
      - enemies_sheet.jpg : Hunter (4 poses), Ambusher (4 poses), Random (5 poses)
      - items_sheet.jpg   : Key, Heart, Coin, Portal
      - Écrans complets   : Title, Game Over, Victory
    """

    def __init__(self, base_dir: str = str(ROOT_DIR / "assets")) -> None:
        self.base_dir = str(Path(base_dir).resolve())
        self.player_sheet = None
        self.character_sheet: Optional[CharacterSpriteSheet] = None
        self.enemies_sheet = None
        self.items_sheet = None
        maps_dir = Path(self.base_dir) / "sprites" / "maps"
        map_paths = sorted(
            path for path in maps_dir.iterdir()
            if path.suffix.lower() in {".jpg", ".png"}
        )
        if not map_paths:
            raise FileNotFoundError(f"Aucun tileset trouve dans {maps_dir}")
        self.dungeon_tiles = DungeonTileSet(
            map_paths[0],
            (46, 46),
        )

        # Écrans
        self.title_screen = None
        self.menu_bg = None
        self.game_over_screen = None
        self.victory_screen = None

        # Dictionnaires de sprites découpés
        self.player_sprites: Dict[str, List[pygame.Surface]] = {}
        self.monster_sprites: Dict[str, Dict[str, List[pygame.Surface]]] = {}
        self.hunter_frames: List[pygame.Surface] = []
        self.ambusher_frames: List[pygame.Surface] = []
        self.random_frames: List[pygame.Surface] = []
        self.items: Dict[str, pygame.Surface] = {}

        # Séquences animées des items
        self.key_frames: List[pygame.Surface] = []
        self.heart_frames: List[pygame.Surface] = []
        self.coin_frames: List[pygame.Surface] = []
        self.portal_frames: List[pygame.Surface] = []

        # Tuiles de décor et d'environnement (Dungeon Tileset)
        self.floor_tiles: List[pygame.Surface] = []
        self.floor_tile: Optional[pygame.Surface] = None
        self.floor_tile_alt: Optional[pygame.Surface] = None
        self.wall_tile: Optional[pygame.Surface] = None
        self.wall_tile_pipe: Optional[pygame.Surface] = None
        self.wall_tile_terminal: Optional[pygame.Surface] = None
        self.wall_corner: Optional[pygame.Surface] = None
        self.wall_t: Optional[pygame.Surface] = None
        self.wood_crate: Optional[pygame.Surface] = None
        self.metal_box: Optional[pygame.Surface] = None
        self.toxic_sludge: List[pygame.Surface] = []
        self.spike_traps: List[pygame.Surface] = []
        self.locked_door: Optional[pygame.Surface] = None
        self.neon_pillars: List[pygame.Surface] = []

        # Cartes Complètes Illustrées Pré-rendues
        self.map_cyberpunk: Optional[pygame.Surface] = None
        self.map_castle: Optional[pygame.Surface] = None
        self.current_map_bg: Optional[pygame.Surface] = None

        self.load_all()

    def _safe_load(self, path: str) -> Optional[pygame.Surface]:
        if os.path.exists(path):
            try:
                img = pygame.image.load(path)
                if pygame.display.get_surface() is not None:
                    return img.convert()
                return img
            except Exception as e:
                print(f"[!] Erreur de chargement pour {path}: {e}")
        return None

    def _extract_sprite(self, sheet: pygame.Surface, rect: pygame.Rect, target_size: Tuple[int, int]) -> pygame.Surface:
        """Découpe un rectangle dans une planche, applique une transparence alpha dynamique (fond noir OU blanc)."""
        sub = sheet.subsurface(rect).copy()

        # Conversion en surface RGBA 32-bit avec véritable couche Alpha
        rgba_surf = pygame.Surface(sub.get_size(), pygame.SRCALPHA, 32)
        rgba_surf.blit(sub, (0, 0))

        # Élimination chirurgicale du fond selon qu'il soit sombre (noir) ou clair (blanc)
        try:
            arr = pygame.surfarray.pixels3d(rgba_surf)
            alpha = pygame.surfarray.pixels_alpha(rgba_surf)

            w, h = sub.get_size()
            corners = [
                [int(x) for x in arr[0, 0]],
                [int(x) for x in arr[w - 1, 0]],
                [int(x) for x in arr[0, h - 1]],
                [int(x) for x in arr[w - 1, h - 1]],
            ]
            avg_corner = sum(sum(c) / 3.0 for c in corners) / 4.0

            if avg_corner > 180:
                # Fond blanc ou très clair (avec seuil anti-artefacts JPEG)
                white_mask = (arr[:, :, 0] >= 225) & (arr[:, :, 1] >= 225) & (arr[:, :, 2] >= 225)
                alpha[white_mask] = 0
            else:
                # Fond noir ou sombre (<= 25)
                dark_mask = (arr[:, :, 0] <= 25) & (arr[:, :, 1] <= 25) & (arr[:, :, 2] <= 25)
                alpha[dark_mask] = 0

            del arr, alpha
        except Exception:
            rgba_surf.set_colorkey((0, 0, 0))

        return pygame.transform.smoothscale(rgba_surf, target_size)

    def load_all(self) -> None:
        # 1. Écrans complets
        title_path = os.path.join(self.base_dir, "screens", "title_screen.jpg")
        menu_path = os.path.join(self.base_dir, "screens", "menu_bg.jpg")
        gover_path = os.path.join(self.base_dir, "screens", "game_over.jpg")
        vict_path = os.path.join(self.base_dir, "screens", "victory.jpg")

        raw_title = self._safe_load(title_path)
        if raw_title:
            self.title_screen = pygame.transform.smoothscale(raw_title, (SCREEN_WIDTH, SCREEN_HEIGHT))

        raw_menu = self._safe_load(menu_path)
        if raw_menu:
            self.menu_bg = pygame.transform.smoothscale(raw_menu, (SCREEN_WIDTH, SCREEN_HEIGHT))

        raw_gover = self._safe_load(gover_path)
        if raw_gover:
            self.game_over_screen = pygame.transform.smoothscale(raw_gover, (SCREEN_WIDTH, SCREEN_HEIGHT))

        raw_vict = self._safe_load(vict_path)
        if raw_vict:
            self.victory_screen = pygame.transform.smoothscale(raw_vict, (SCREEN_WIDTH, SCREEN_HEIGHT))

        # 2. Chargement du Joueur Actif
        ps_candidates = [
            os.path.join(self.base_dir, "sprites", "characters", "player_sheet.jpg"),
            os.path.join(self.base_dir, "sprites", "player_sheet.jpg"),
        ]
        for p in ps_candidates:
            if os.path.exists(p):
                self.load_player(p)
                break

        # 3. Chargement des Ennemis
        self.load_enemies()

        # 4. Chargement des Objets & Éléments Interactifs
        self.load_items()

        # 5. Chargement des Tuiles du Labyrinthe
        self.load_tiles()

    def load_player(self, file_path: str) -> bool:
        """Charge dynamiquement n'importe quel personnage depuis une planche de sprites."""
        loaded = self._safe_load(file_path)
        if not loaded:
            return False
        self.player_sheet = loaded
        self.character_sheet = CharacterSpriteSheet(Path(file_path), (40, 40))
        poses = self.character_sheet
        down_idle = poses.get(CharacterPose.IDLE_DOWN)
        up_idle = poses.get(CharacterPose.IDLE_UP)
        right_idle = poses.get(CharacterPose.IDLE_RIGHT)
        left_idle = pygame.transform.flip(right_idle, True, False)

        down_walk = [
            down_idle,
            poses.get(CharacterPose.WALK_DOWN),
        ]
        up_walk = [
            up_idle,
            poses.get(CharacterPose.WALK_UP),
        ]
        right_walk = [
            right_idle,
            poses.get(CharacterPose.WALK_RIGHT_1),
            poses.get(CharacterPose.WALK_RIGHT_2),
        ]
        left_walk = [pygame.transform.flip(f, True, False) for f in right_walk]

        shoot_down = poses.get(CharacterPose.ATTACK_DOWN)
        shoot_up = poses.get(CharacterPose.ATTACK_UP)
        shoot_right = poses.get(CharacterPose.ATTACK_RIGHT)
        shoot_left = pygame.transform.flip(shoot_right, True, False)
        shoot_burst = poses.get(CharacterPose.ATTACK_GUARD)
        hurt_1 = poses.get(CharacterPose.DAMAGE_1)
        hurt_2 = poses.get(CharacterPose.DAMAGE_2)
        death_fall = poses.get(CharacterPose.DEATH_SPECIAL)
        death_ground = poses.get(CharacterPose.DEATH)

        self.player_sprites = {
            "DOWN": down_walk,
            "UP": up_walk,
            "RIGHT": right_walk,
            "LEFT": left_walk,
            "SHOOT_DOWN": [shoot_down, shoot_burst],
            "SHOOT_UP": [shoot_up, shoot_burst],
            "SHOOT_RIGHT": [shoot_right, shoot_burst],
            "SHOOT_LEFT": [shoot_left, pygame.transform.flip(shoot_burst, True, False)],
            "HURT": [hurt_1, hurt_2],
            "DEATH_FALL": [death_fall],
            "DEATH_GROUND": [death_ground],
            "DEATH": [hurt_1, hurt_2, death_fall, death_ground],
        }
        return True

    def get_character_preview(
        self,
        file_path: str,
        size: Tuple[int, int] = (120, 120),
        anim_category: str = "IDLE",
        frame_idx: int = 0
    ) -> Optional[pygame.Surface]:
        """Extrait dynamiquement n'importe quelle pose ou frame d'animation (Idle, Marche, Attaque, Dégâts, Mort)."""
        sheet = self._safe_load(file_path)
        if not sheet:
            return None
        cw = sheet.get_width() // 4
        ch = sheet.get_height() // 4

        row = 0
        col = 0
        if anim_category == "IDLE":
            row = 0
            col = frame_idx % 4
        elif anim_category == "WALK":
            row = 1
            col = frame_idx % 4
        elif anim_category == "ATTACK":
            row = 2
            col = frame_idx % 4
        elif anim_category == "DAMAGE":
            row = 3
            col = frame_idx % 2
        elif anim_category == "DEATH":
            row = 3
            col = 2 + (frame_idx % 2)

        return self._extract_sprite(sheet, pygame.Rect(col * cw, row * ch, cw, ch), size)

    def _slice_monster_sheet(self, sheet_path: str) -> Dict[str, List[pygame.Surface]]:
        sheet = self._safe_load(sheet_path)
        if not sheet:
            return {}
        cw = sheet.get_width() // 4
        ch = sheet.get_height() // 4

        # Row 0 : Idle (4 frames)
        idle = [self._extract_sprite(sheet, pygame.Rect(c * cw, 0, cw, ch), (42, 42)) for c in range(4)]
        # Row 1 : Walk / Stalk (4 frames)
        walk = [self._extract_sprite(sheet, pygame.Rect(c * cw, ch, cw, ch), (42, 42)) for c in range(4)]
        # Row 2 : Attack (4 frames)
        attack = [self._extract_sprite(sheet, pygame.Rect(c * cw, 2 * ch, cw, ch), (46, 46)) for c in range(4)]
        # Row 3 : Hurt & Death (4 frames)
        hurt_1 = self._extract_sprite(sheet, pygame.Rect(0, 3 * ch, cw, ch), (44, 44))
        hurt_2 = self._extract_sprite(sheet, pygame.Rect(cw, 3 * ch, cw, ch), (44, 44))
        death_fall = self._extract_sprite(sheet, pygame.Rect(2 * cw, 3 * ch, cw, ch), (44, 44))
        death_dissolve = self._extract_sprite(sheet, pygame.Rect(3 * cw, 3 * ch, cw, ch), (44, 44))

        return {
            "IDLE": idle,
            "WALK": walk,
            "ATTACK": attack,
            "HURT": [hurt_1, hurt_2],
            "DEATH_FALL": [death_fall],
            "DEATH_GROUND": [death_dissolve],
            "DEATH": [hurt_1, hurt_2, death_fall, death_dissolve],
        }

    def load_enemies(self) -> None:
        """Charge et découpe les frames d'animation individuelles des trois types de monstres."""
        self.hunter_frames.clear()
        self.ambusher_frames.clear()
        self.random_frames.clear()
        self.monster_sprites.clear()

        # 1. Hunter (Minotaure cornu des ombres)
        h_path = os.path.join(self.base_dir, "sprites", "hunter_sheet.jpg")
        h_dict = self._slice_monster_sheet(h_path)
        if h_dict:
            self.monster_sprites["Hunter"] = h_dict
            self.hunter_frames.extend(h_dict.get("WALK", []))

        # 2. Ambusher (Ninja spectral violet)
        a_path = os.path.join(self.base_dir, "sprites", "ambusher_sheet.jpg")
        a_dict = self._slice_monster_sheet(a_path)
        if a_dict:
            self.monster_sprites["Ambusher"] = a_dict
            self.ambusher_frames.extend(a_dict.get("WALK", []))

        # 3. Random Slime (Slime cyclope vert toxique)
        s_path = os.path.join(self.base_dir, "sprites", "slime_sheet.jpg")
        s_dict = self._slice_monster_sheet(s_path)
        if s_dict:
            self.monster_sprites["RandomEnemy"] = s_dict
            self.monster_sprites["Slime"] = s_dict
            self.random_frames.extend(s_dict.get("WALK", []))

        # Fallback si jamais les planches individuelles ne sont pas trouvées
        if not self.hunter_frames:
            es_path = os.path.join(self.base_dir, "sprites", "enemies_sheet.jpg")
            raw_es = self._safe_load(es_path)
            if raw_es:
                sx = raw_es.get_width() / 1024.0
                sy = raw_es.get_height() / 1024.0
                hunter_cols = [(29, 231), (254, 515), (531, 787), (813, 1003)]
                for x1, x2 in hunter_cols:
                    rect = pygame.Rect(int(x1 * sx), int(60 * sy), int((x2 - x1) * sx), int(270 * sy))
                    self.hunter_frames.append(self._extract_sprite(raw_es, rect, (42, 42)))

    def load_items(self) -> None:
        """Charge et découpe les frames d'animation des objets (clés, cœurs, pièces, portail)."""
        self.key_frames.clear()
        self.heart_frames.clear()
        self.coin_frames.clear()
        self.portal_frames.clear()

        anim_items_path = os.path.join(self.base_dir, "sprites", "items_animated.jpg")
        raw_items_anim = self._safe_load(anim_items_path)
        if raw_items_anim:
            sx = raw_items_anim.get_width() / 1024.0
            sy = raw_items_anim.get_height() / 1024.0

            # Key (Ligne 1 : 4 frames d'oscillation et scintillement)
            key_cols = [(86, 175), (327, 446), (588, 713), (854, 942)]
            for x1, x2 in key_cols:
                rect = pygame.Rect(int(x1 * sx), int(20 * sy), int((x2 - x1) * sx), int(210 * sy))
                self.key_frames.append(self._extract_sprite(raw_items_anim, rect, (32, 32)))

            # Heart (Ligne 2 : 4 frames de pulsation cardiaque)
            heart_cols = [(41, 190), (286, 482), (520, 760), (809, 983)]
            for x1, x2 in heart_cols:
                rect = pygame.Rect(int(x1 * sx), int(250 * sy), int((x2 - x1) * sx), int(230 * sy))
                self.heart_frames.append(self._extract_sprite(raw_items_anim, rect, (28, 28)))

            # Coin (Ligne 3 : 5 frames de rotation 3D fluide)
            coin_cols = [(25, 220), (266, 398), (485, 540), (625, 758), (804, 987)]
            for x1, x2 in coin_cols:
                rect = pygame.Rect(int(x1 * sx), int(500 * sy), int((x2 - x1) * sx), int(220 * sy))
                self.coin_frames.append(self._extract_sprite(raw_items_anim, rect, (26, 26)))

            # Portal (Ligne 4 : 4 frames de vortex cyan tourbillonnant)
            portal_cols = [(15, 241), (271, 497), (527, 753), (783, 1009)]
            for x1, x2 in portal_cols:
                rect = pygame.Rect(int(x1 * sx), int(730 * sy), int((x2 - x1) * sx), int(270 * sy))
                self.portal_frames.append(self._extract_sprite(raw_items_anim, rect, (44, 44)))

        # Fallback planche statique si nécessaire
        is_path = os.path.join(self.base_dir, "sprites", "items_sheet.jpg")
        self.items_sheet = self._safe_load(is_path)
        if self.items_sheet:
            sx = self.items_sheet.get_width() / 1024.0
            sy = self.items_sheet.get_height() / 1024.0
            self.items["KEY"] = self._extract_sprite(
                self.items_sheet, pygame.Rect(int(86 * sx), int(66 * sy), int(385 * sx), int(400 * sy)), (32, 32)
            )
            self.items["HEART"] = self._extract_sprite(
                self.items_sheet, pygame.Rect(int(569 * sx), int(80 * sy), int(387 * sx), int(431 * sy)), (28, 28)
            )
            self.items["COIN"] = self._extract_sprite(
                self.items_sheet, pygame.Rect(int(85 * sx), int(593 * sy), int(426 * sx), int(357 * sy)), (26, 26)
            )
            self.items["PORTAL"] = self._extract_sprite(
                self.items_sheet, pygame.Rect(int(512 * sx), int(512 * sy), int(477 * sx), int(451 * sy)), (42, 42)
            )

    def load_tiles(self) -> None:
        """Charge et découpe les tuiles d'environnement (sol, murs, caisses, boue, portes, piliers)."""
        tiles_path = os.path.join(self.base_dir, "sprites", "dungeon_tileset.jpg")
        raw_tiles = self._safe_load(tiles_path)
        self.floor_tiles.clear()
        if raw_tiles:
            sx = raw_tiles.get_width() / 1024.0
            sy = raw_tiles.get_height() / 1024.0

            # 5 Variations de sols (Row 0 : y=4, h=200)
            # Sol pierre moussue, sol terre battue aux shurikens, tatami bois parquet, pavé emblème Konoha, pierre fissurée
            floor_cols = [(5, 202), (211, 406), (414, 610), (617, 814), (822, 1019)]
            for x1, x2 in floor_cols:
                rect = pygame.Rect(int(x1 * sx), int(4 * sy), int((x2 - x1) * sx), int(200 * sy))
                self.floor_tiles.append(self._extract_sprite(raw_tiles, rect, (46, 46)))

            self.floor_tile = self.floor_tiles[0]
            self.floor_tile_alt = self.floor_tiles[1]

            # Murs de forteresse ninja avec toits de tuiles, parchemins et talismans (Row 1 : y=210, h=197)
            self.wall_tile = self._extract_sprite(raw_tiles, pygame.Rect(int(5 * sx), int(210 * sy), int(197 * sx), int(197 * sy)), (46, 46))
            self.wall_tile_pipe = self._extract_sprite(raw_tiles, pygame.Rect(int(211 * sx), int(210 * sy), int(195 * sx), int(197 * sy)), (46, 46))
            self.wall_corner = self._extract_sprite(raw_tiles, pygame.Rect(int(414 * sx), int(210 * sy), int(196 * sx), int(197 * sy)), (46, 46))
            self.wall_t = self._extract_sprite(raw_tiles, pygame.Rect(int(617 * sx), int(210 * sy), int(197 * sx), int(197 * sy)), (46, 46))
            self.wall_tile_terminal = self._extract_sprite(raw_tiles, pygame.Rect(int(822 * sx), int(210 * sy), int(197 * sx), int(197 * sy)), (46, 46))

            # Caisses et obstacles shinobi (Row 2 : y=425, h=170)
            # Caisse en bois nouée de cordes ninja et caisse blindée kanji '忍' (Shinobi)
            self.wood_crate = self._extract_sprite(raw_tiles, pygame.Rect(int(211 * sx), int(425 * sy), int(195 * sx), int(170 * sy)), (42, 42))
            self.metal_box = self._extract_sprite(raw_tiles, pygame.Rect(int(414 * sx), int(425 * sy), int(196 * sx), int(170 * sy)), (42, 42))

            # Dangers & Pièges (Row 3 : y=617, h=198)
            # Flaque d'acide / chakra toxique, lit de kunai aiguisés, piège de piques en terre, cratère de chakra bleu
            self.toxic_sludge = [
                self._extract_sprite(raw_tiles, pygame.Rect(int(5 * sx), int(617 * sy), int(197 * sx), int(198 * sy)), (46, 46)),
                self._extract_sprite(raw_tiles, pygame.Rect(int(617 * sx), int(617 * sy), int(197 * sx), int(198 * sy)), (46, 46)),
            ]
            self.spike_traps = [
                self._extract_sprite(raw_tiles, pygame.Rect(int(211 * sx), int(617 * sy), int(195 * sx), int(198 * sy)), (46, 46)),
                self._extract_sprite(raw_tiles, pygame.Rect(int(414 * sx), int(617 * sy), int(196 * sx), int(198 * sy)), (46, 46)),
            ]

            # Décor & Utilitaires (Row 4 : y=822, h=196)
            # Porte de prison renforcée avec serrure numérique
            self.locked_door = self._extract_sprite(raw_tiles, pygame.Rect(int(150 * sx), int(800 * sy), int(270 * sx), int(210 * sy)), (46, 46))
            # 4 tubes / capsules d'incubation de chakra scellées par des cordes et talismans
            tube_cols = [(250, 365), (455, 565), (655, 765), (855, 965)]
            self.neon_pillars = [
                self._extract_sprite(raw_tiles, pygame.Rect(int(x1 * sx), int(822 * sy), int((x2 - x1) * sx), int(196 * sy)), (42, 46))
                for x1, x2 in tube_cols
            ]

        # Chargement des Cartes Complètes Illustrées Pré-rendues
        cyber_path = os.path.join(self.base_dir, "sprites", "full_map_cyberpunk.jpg")
        castle_path = os.path.join(self.base_dir, "sprites", "full_map_castle.jpg")
        self.map_cyberpunk = self._safe_load(cyber_path)
        self.map_castle = self._safe_load(castle_path)


# -----------------------------------------------------------------------------
# Application Graphique Principale (GUI)
# -----------------------------------------------------------------------------
class ArcadeGUI:
    """
    Interface Graphique Pygame intégrant le moteur de jeu, les animations,
    le rendu du labyrinthe néon et les vrais sprites.
    """

    STATE_TITLE = "TITLE"
    STATE_MENU = "MENU"
    STATE_CHAR_SELECT = "CHAR_SELECT"
    STATE_MAP_SELECT = "MAP_SELECT"
    STATE_MONSTER_SELECT = "MONSTER_SELECT"
    STATE_PLAYING = "PLAYING"
    STATE_GAMEOVER = "GAMEOVER"
    STATE_VICTORY = "VICTORY"

    MAX_ENEMIES = 10

    MENU_OPTIONS = [
        "JOUER",
        "CHOIX DU HÉROS",
        "CHOIX DE LA CARTE",
        "CHOIX DU MONSTRE",
        "QUITTER"
    ]

    ANIM_CATEGORIES = ["IDLE", "WALK", "ATTACK", "DAMAGE", "DEATH"]
    ANIM_LABELS = {
        "IDLE": ("1. REPOS", (57, 255, 20)),
        "WALK": ("2. MARCHE", (0, 220, 255)),
        "ATTACK": ("3. ATTAQUE", (255, 220, 40)),
        "DAMAGE": ("4. DÉGÂTS", (255, 120, 30)),
        "DEATH": ("5. MORT", (255, 40, 60)),
    }

    def __init__(self) -> None:
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        logo_path = ROOT_DIR / "assets" / "logos" / "logo.jpg"
        logo = pygame.image.load(str(logo_path)).convert()
        pygame.display.set_icon(pygame.transform.smoothscale(logo, (64, 64)))
        pygame.display.set_caption("⚡ MAZE HUNTER — Arcade Edition ⚡")
        self.clock = pygame.time.Clock()

        # Polices d'arcade
        self.font_title = pygame.font.SysFont("Impact", 44)
        self.font_start = pygame.font.SysFont("Impact", 38, bold=True)
        self.font_hud = pygame.font.SysFont("Consolas", 20, bold=True)
        self.font_retro = pygame.font.SysFont("Lucida Console", 18, bold=True)

        # Chargement des assets graphiques
        self.assets = AssetManager()

        level_files = (
            str(ROOT_DIR / "levels" / "level1.txt"),
            str(ROOT_DIR / "levels" / "level2.txt"),
        )
        self.game = Game(level_files)
        self.game.load_level()
        self.enemy_count = max(1, len(self.game.enemies))

        self.state = self.STATE_TITLE
        self.anim_tick = 0
        self.enemy_move_timer_ms = 0
        self.player_dir = "DOWN"
        self.player_walk_idx = 0

        # Position interne de repli si Player n'est pas encore codé
        self.fallback_player_pos = [1, 1]
        self.fallback_lives = 3
        self.high_score = 0

        # Système de Menu & Roster de Personnages
        self.menu_index: int = 0
        self.char_list: List[str] = self._discover_characters()
        self.char_index: int = 0
        self.char_anim_mode: int = 0
        self.preview_cache: Dict[str, pygame.Surface] = {}

        # Charger le héros sélectionné par défaut
        self.load_selected_character()

        # Système de Cartes & Monstres Modulaires
        self.map_list: List[str] = self._discover_maps()
        self.map_index: int = 0
        self.load_selected_map()

        self.monster_list: List[str] = self._discover_monsters()
        self.monster_index: int = 0
        self.monster_anim_mode: int = 0
        self.load_selected_monster()

        # Système d'Attaque, Dégâts, Mort & Combat Laser
        self.is_attacking: int = 0
        self.damage_timer: int = 0
        self.death_timer: int = 0
        self.previous_lives: int = 3
        self.projectiles: List[Dict[str, Any]] = []
        self.particles: List[Dict[str, Any]] = []
        self.dying_enemies: List[Dict[str, Any]] = []
        self.floating_texts: List[Dict[str, Any]] = []

        # Thème et Mode de Rendu ("BLOCKS" avec dungeon_tileset par défaut, "MAP_HD", "COLORS")
        self.map_theme: str = "CYBERPUNK"
        self.render_mode: str = "BLOCKS"  # "BLOCKS" par défaut comme dungeon_tileset.jpg
        self.show_grid: bool = True       # Grille tactique lumineuse pour visualiser les cases exactes

    def _discover_characters(self) -> List[str]:
        """Découvre tous les personnages disponibles dans assets/sprites/characters/."""
        chars_dir = os.path.join(self.assets.base_dir, "sprites", "characters")
        if not os.path.exists(chars_dir):
            return ["player_sheet.jpg"]
        files = [f for f in os.listdir(chars_dir) if f.lower().endswith((".jpg", ".png"))]
        files.sort()
        if "player_sheet.jpg" in files:
            files.remove("player_sheet.jpg")
            files.insert(0, "player_sheet.jpg")
        return files or ["player_sheet.jpg"]

    def _format_char_name(self, filename: str) -> str:
        """Formate le nom complet du héros pour l'affichage arcade."""
        name_map = {
            "player_sheet.jpg": "Héros Traditionnel (Selham & Tarbouche)",
            "me-hero.jpg": "Moroccan Hero (Tarbouche & Djellaba)",
            "mohamed-6.jpg": "Sa Majesté Royale",
            "goku.jpg": "Son Goku (Super Saiyan)",
            "naruto.jpg": "Naruto Uzumaki (Hokage)",
            "luffy.jpg": "Monkey D. Luffy (Gear 5)",
            "batman.jpg": "The Dark Knight (Batman)",
            "itachi.jpg": "Itachi Uchiha (Sharingan)",
            "Levi-Ackerman.jpg": "Caporal Levi Ackerman",
            "saitama.jpg": "Saitama (One Punch Man)",
            "sukuna.jpg": "Ryomen Sukuna (Roi des Fléaux)",
            "Sung-Jinwoo.jpg": "Sung Jin-Woo (Monarque des Ombres)",
            "zoro.jpg": "Roronoa Zoro (Santoryu)",
            "superman.jpg": "Superman (Man of Steel)",
            "gojo-saturo.jpg": "Satoru Gojo (Infini)",
            "cid.jpg": "Cid Kagenou (Lord Shadow)",
            "flash.jpg": "The Flash (Speed Force)",
            "cyber-farmer.jpg": "Cyber Farmer",
            "main-player.jpg": "Cyber Hunter (Arcade Pilot)",
            "mother.jpg": "L'Héroïne Mère",
            "madara.jpg": "Madara Uchiha",
        }
        if filename in name_map:
            return name_map[filename]
        base = os.path.splitext(filename)[0]
        return base.replace("-", " ").replace("_", " ").title()

    def load_selected_character(self) -> None:
        """Active le personnage sélectionné dans le moteur de jeu."""
        if not self.char_list:
            return
        selected_file = self.char_list[self.char_index]
        char_path = os.path.join(self.assets.base_dir, "sprites", "characters", selected_file)
        self.assets.load_player(char_path)

    def get_char_preview(
        self,
        filename: str,
        size: Tuple[int, int] = (120, 120),
        anim_category: str = "IDLE",
        frame_idx: int = 0
    ) -> Optional[pygame.Surface]:
        """Retourne l'aperçu du héros avec mise en cache dynamique par catégorie et frame."""
        key = f"{filename}_{size[0]}_{size[1]}_{anim_category}_{frame_idx}"
        if key in self.preview_cache:
            return self.preview_cache[key]
        char_path = os.path.join(self.assets.base_dir, "sprites", "characters", filename)
        prev = self.assets.get_character_preview(char_path, size, anim_category, frame_idx)
        if prev:
            self.preview_cache[key] = prev
        return prev

    # --- Gestion Dynamique des Cartes (assets/sprites/maps/) ---
    def _discover_maps(self) -> List[str]:
        """Découvre dynamiquement toutes les cartes présentes dans assets/sprites/maps/."""
        maps_dir = os.path.join(self.assets.base_dir, "sprites", "maps")
        if not os.path.exists(maps_dir):
            os.makedirs(maps_dir, exist_ok=True)
            return ["cyberpunk_neon.jpg", "castle_citadel.jpg"]
        files = [f for f in os.listdir(maps_dir) if f.lower().endswith((".jpg", ".png"))]
        files.sort()
        return files or ["cyberpunk_neon.jpg"]

    def _format_map_name(self, filename: str) -> str:
        """Formate le nom complet de la carte pour l'affichage arcade."""
        name_map = {
            "Donjon.png": "Donjon Médiéval",
            "jungle.jpg": "Jungle",
            "morocco.jpg": "Labyrinthe Marocain Ancestral",
            "naruto.jpg": "Arène Shinobi Ninja (Naruto)",
            "cyberpunk_neon.jpg": "Complexe Cyber-Néon",
            "castle_citadel.jpg": "Citadelle Médiévale",
            "grid_colored_reference.png": "Grille de Référence Tactique",
        }
        if filename in name_map:
            return name_map[filename]
        base = os.path.splitext(filename)[0]
        return base.replace("-", " ").replace("_", " ").title()

    def load_selected_map(self) -> None:
        """Charge le tileset sélectionné pour le rendu du labyrinthe."""
        if not self.map_list:
            return
        selected_file = self.map_list[self.map_index]
        map_path = Path(self.assets.base_dir) / "sprites" / "maps" / selected_file
        tile_size = self.assets.dungeon_tiles.tile_size
        self.assets.dungeon_tiles = DungeonTileSet(map_path, tile_size)
        raw = self.assets._safe_load(str(map_path))
        if raw is None:
            raise ValueError(f"Impossible de charger la carte : {map_path}")
        self.assets.current_map_bg = raw

    def get_map_preview(self, filename: str, size: Tuple[int, int] = (240, 240)) -> Optional[pygame.Surface]:
        """Retourne l'aperçu miniature de la carte sélectionnée avec mise en cache."""
        key = f"map_{filename}_{size[0]}_{size[1]}"
        if key in self.preview_cache:
            return self.preview_cache[key]
        map_path = os.path.join(self.assets.base_dir, "sprites", "maps", filename)
        raw = self.assets._safe_load(map_path)
        if raw:
            prev = pygame.transform.smoothscale(raw, size)
            self.preview_cache[key] = prev
            return prev
        return None

    # --- Gestion Dynamique des Monstres (assets/sprites/monsters/) ---
    def _discover_monsters(self) -> List[str]:
        """Découvre dynamiquement tous les monstres présents dans assets/sprites/monsters/."""
        monsters_dir = os.path.join(self.assets.base_dir, "sprites", "monsters")
        if not os.path.exists(monsters_dir):
            os.makedirs(monsters_dir, exist_ok=True)
            return ["hunter_minotaur.jpg", "ambusher_ninja.jpg", "toxic_slime.jpg"]
        files = [f for f in os.listdir(monsters_dir) if f.lower().endswith((".jpg", ".png"))]
        files.sort()
        return files or ["hunter_minotaur.jpg"]

    def _format_monster_name(self, filename: str) -> str:
        """Formate le nom complet du monstre pour l'affichage arcade."""
        name_map = {
            "hunter_minotaur.jpg": "Minotaure des Ombres (Hunter)",
            "ambusher_ninja.jpg": "Ninja des Ténèbres (Ambusher)",
            "toxic_slime.jpg": "Slime Borgne Toxique (Random)",
        }
        if filename in name_map:
            return name_map[filename]
        base = os.path.splitext(filename)[0]
        return base.replace("-", " ").replace("_", " ").title()

    def load_selected_monster(self) -> None:
        """Charge le monstre actif sélectionné dans les assets."""
        if not self.monster_list:
            return
        selected_file = self.monster_list[self.monster_index]
        sheet_path = os.path.join(self.assets.base_dir, "sprites", "monsters", selected_file)
        m_dict = self.assets._slice_monster_sheet(sheet_path)
        if m_dict:
            # Associer le monstre sélectionné au rôle principal
            self.assets.monster_sprites["Hunter"] = m_dict
            self.assets.monster_sprites["SelectedMonster"] = m_dict

    def get_monster_preview(
        self,
        filename: str,
        size: Tuple[int, int] = (140, 140),
        anim_category: str = "IDLE",
        frame_idx: int = 0
    ) -> Optional[pygame.Surface]:
        """Retourne l'aperçu animé du monstre avec cache."""
        key = f"mon_{filename}_{size[0]}_{size[1]}_{anim_category}_{frame_idx}"
        if key in self.preview_cache:
            return self.preview_cache[key]
        sheet_path = os.path.join(self.assets.base_dir, "sprites", "monsters", filename)
        prev = self.assets.get_character_preview(sheet_path, size, anim_category, frame_idx)
        if prev:
            self.preview_cache[key] = prev
        return prev

    def spawn_particles(self, px: float, py: float, color: Tuple[int, int, int], count: int = 12) -> None:
        """Génère une gerbe de particules lumineuses pour les impacts."""
        import random
        for _ in range(count):
            speed = random.uniform(2.0, 5.0)
            self.particles.append({
                "x": px,
                "y": py,
                "vx": speed * random.uniform(-1, 1),
                "vy": speed * random.uniform(-1, 1),
                "color": color,
                "life": random.randint(10, 20),
                "max_life": 20,
                "size": random.randint(2, 4),
            })

    def trigger_damage(self) -> None:
        """Déclenche l'animation de blessure/dégâts avec flash rouge et particules."""
        self.damage_timer = 24
        p_row, p_col = self.fallback_player_pos
        if self.game.player and hasattr(self.game.player, "position"):
            p_row, p_col = self.game.player.position

        maze = self.game.maze
        if maze:
            hud_height = 70
            available_w = SCREEN_WIDTH - 40
            available_h = SCREEN_HEIGHT - hud_height - 30
            cell_size = min(available_w // maze.width, available_h // maze.height, 46)
            start_x = (SCREEN_WIDTH - (cell_size * maze.width)) // 2
            start_y = hud_height + (available_h - (cell_size * maze.height)) // 2
            px = start_x + p_col * cell_size + cell_size // 2
            py = start_y + p_row * cell_size + cell_size // 2
            self.spawn_particles(px, py, (255, 40, 40), 16)

    def trigger_death(self) -> None:
        """Déclenche la séquence cinématique de mort complète en 3 étapes avec décomposition."""
        if self.death_timer > 0:
            return
        self.death_timer = 85
        p_row, p_col = self.fallback_player_pos
        if self.game.player and hasattr(self.game.player, "position"):
            p_row, p_col = self.game.player.position

        maze = self.game.maze
        if maze:
            hud_height = 70
            available_w = SCREEN_WIDTH - 40
            available_h = SCREEN_HEIGHT - hud_height - 30
            cell_size = min(available_w // maze.width, available_h // maze.height, 46)
            start_x = (SCREEN_WIDTH - (cell_size * maze.width)) // 2
            start_y = hud_height + (available_h - (cell_size * maze.height)) // 2
            px = start_x + p_col * cell_size + cell_size // 2
            py = start_y + p_row * cell_size + cell_size // 2
            self.spawn_particles(px, py, (255, 80, 20), 32)

    def trigger_attack(self) -> None:
        """Déclenche le tir laser du joueur dans sa direction courante."""
        self.is_attacking = 12
        p_row, p_col = self.fallback_player_pos
        if self.game.player and hasattr(self.game.player, "position"):
            p_row, p_col = self.game.player.position

        dir_map = {
            "UP": (-1, 0),
            "DOWN": (1, 0),
            "LEFT": (0, -1),
            "RIGHT": (0, 1),
        }
        dr, dc = dir_map.get(self.player_dir, (0, 1))

        maze = self.game.maze
        if not maze:
            return

        hud_height = 70
        available_w = SCREEN_WIDTH - 40
        available_h = SCREEN_HEIGHT - hud_height - 30
        cell_size = min(available_w // maze.width, available_h // maze.height, 46)
        start_x = (SCREEN_WIDTH - (cell_size * maze.width)) // 2
        start_y = hud_height + (available_h - (cell_size * maze.height)) // 2

        bullet_x = start_x + p_col * cell_size + cell_size // 2
        bullet_y = start_y + p_row * cell_size + cell_size // 2

        self.projectiles.append({
            "x": float(bullet_x),
            "y": float(bullet_y),
            "vx": float(dc * 14),
            "vy": float(dr * 14),
            "dr": dr,
            "dc": dc,
            "dist_left": cell_size * 9,
            "cell_size": cell_size,
            "start_x": start_x,
            "start_y": start_y,
        })

    def update_combat(self) -> None:
        """Met à jour les projectiles laser, les particules et les timers d'animation."""
        if self.is_attacking > 0:
            self.is_attacking -= 1

        if self.damage_timer > 0:
            self.damage_timer -= 1

        if self.death_timer > 0:
            self.death_timer -= 1
            if self.death_timer == 1:
                self.state = self.STATE_GAMEOVER

        # 1. Mise à jour des particules
        for p in self.particles[:]:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= 1
            if p["life"] <= 0:
                self.particles.remove(p)

        # 2. Mise à jour des tirs laser
        maze = self.game.maze
        if not maze:
            return

        for proj in self.projectiles[:]:
            proj["x"] += proj["vx"]
            proj["y"] += proj["vy"]
            proj["dist_left"] -= (abs(proj["vx"]) + abs(proj["vy"]))

            cell_size = proj["cell_size"]
            start_x = proj["start_x"]
            start_y = proj["start_y"]

            grid_c = int((proj["x"] - start_x) // cell_size)
            grid_r = int((proj["y"] - start_y) // cell_size)

            # Impact hors limites
            if not maze.is_in_bounds((grid_r, grid_c)):
                self.spawn_particles(proj["x"], proj["y"], (0, 220, 255), 6)
                self.projectiles.remove(proj)
                continue

            cell_char = maze.get_cell((grid_r, grid_c))

            # Impact sur murs, portes fermées ou piliers
            if cell_char in ("#", "D", "O"):
                self.spawn_particles(proj["x"], proj["y"], (57, 255, 20), 8)
                self.projectiles.remove(proj)
                continue

            # Destruction de caisse en bois 'B'
            if cell_char == "B":
                maze.set_cell((grid_r, grid_c), ".")
                self.game.score_manager.add_points(25)
                self.spawn_particles(proj["x"], proj["y"], (210, 140, 50), 16)
                self.projectiles.remove(proj)
                continue

            # Impact sur un monstre
            hit_enemy = None
            for enemy in self.game.enemies:
                if hasattr(enemy, "position") and enemy.position == (grid_r, grid_c):
                    hit_enemy = enemy
                    break

            if hit_enemy:
                self.game.score_manager.add_points(150)
                en_name = getattr(hit_enemy, "name", "Hunter")
                en_type = "Hunter" if "Hunter" in en_name else ("Ambusher" if "Ambusher" in en_name else "RandomEnemy")

                # Particules d'impact spécifiques au monstre
                part_col = (255, 40, 40) if en_type == "Hunter" else ((190, 50, 255) if en_type == "Ambusher" else (50, 255, 60))
                self.spawn_particles(proj["x"], proj["y"], part_col, 20)

                # Déclencher la séquence de mort complète du monstre (45 frames)
                self.dying_enemies.append({
                    "type": en_type,
                    "pos": (grid_r, grid_c),
                    "timer": 45,
                    "max_timer": 45,
                })

                # Score flottant animé (+150)
                self.floating_texts.append({
                    "text": "+150 PTS",
                    "x": float(proj["x"]),
                    "y": float(proj["y"]),
                    "color": (255, 230, 40),
                    "life": 35,
                })

                if hit_enemy in self.game.enemies:
                    self.game.enemies.remove(hit_enemy)
                self.projectiles.remove(proj)
                continue

            # Fin de portée
            if proj["dist_left"] <= 0:
                self.spawn_particles(proj["x"], proj["y"], (0, 220, 255), 6)
                self.projectiles.remove(proj)

        # 3. Mise à jour des monstres en cours de trépas (animation de mort)
        for de in self.dying_enemies[:]:
            de["timer"] -= 1
            if de["timer"] <= 0:
                self.dying_enemies.remove(de)

        # 4. Mise à jour des scores flottants
        for ft in self.floating_texts[:]:
            ft["y"] -= 0.8
            ft["life"] -= 1
            if ft["life"] <= 0:
                self.floating_texts.remove(ft)

    def run(self) -> None:
        running = True
        while running:
            dt = self.clock.tick(FPS)
            self.anim_tick += 1

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_keydown(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_pointer_down(event.pos)
                elif event.type == pygame.FINGERDOWN:
                    self.handle_pointer_down(
                        (
                            int(event.x * SCREEN_WIDTH),
                            int(event.y * SCREEN_HEIGHT),
                        )
                    )

            # Mise à jour du combat
            if self.state == self.STATE_PLAYING:
                self.update_combat()
                self.enemy_move_timer_ms += dt
                if self.enemy_move_timer_ms >= ENEMY_MOVE_INTERVAL_MS:
                    self.enemy_move_timer_ms %= ENEMY_MOVE_INTERVAL_MS
                    previous_lives = self.game.player.lives
                    self.game.update_enemies()
                    current_lives = self.game.player.lives
                    if current_lives < previous_lives:
                        if current_lives > 0:
                            self.trigger_damage()
                        else:
                            self.trigger_death()
                    self.previous_lives = current_lives
                    if self.game.is_game_over() and self.death_timer == 0:
                        self.trigger_death()
                    elif self.game.is_victory():
                        self.state = self.STATE_VICTORY

            # Rendu selon l'état du jeu
            if self.state == self.STATE_TITLE:
                self.render_title()
            elif self.state == self.STATE_MENU:
                self.render_menu()
            elif self.state == self.STATE_CHAR_SELECT:
                self.render_char_select()
            elif self.state == self.STATE_MAP_SELECT:
                self.render_map_select()
            elif self.state == self.STATE_MONSTER_SELECT:
                self.render_monster_select()
            elif self.state == self.STATE_PLAYING:
                self.render_game()
            elif self.state == self.STATE_GAMEOVER:
                self.render_game_over()
            elif self.state == self.STATE_VICTORY:
                self.render_victory()

            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def handle_pointer_down(self, pos: Tuple[int, int]) -> None:
        """Traduit les appuis tactiles ou clics en actions de jeu."""
        x, y = pos
        center_x = SCREEN_WIDTH // 2

        if self.state == self.STATE_TITLE:
            self.handle_keydown(pygame.K_SPACE)
            return

        if self.state == self.STATE_MENU:
            start_y = 155
            for index in range(len(self.MENU_OPTIONS)):
                option_rect = pygame.Rect(center_x - 220, start_y + index * 46, 440, 40)
                if option_rect.collidepoint(pos):
                    self.menu_index = index
                    self.handle_keydown(pygame.K_RETURN)
                    return

        elif self.state in (
            self.STATE_CHAR_SELECT,
            self.STATE_MAP_SELECT,
            self.STATE_MONSTER_SELECT,
        ):
            if y >= SCREEN_HEIGHT - 110:
                self.handle_keydown(pygame.K_RETURN)
                return

            if self.state == self.STATE_MONSTER_SELECT:
                count_rect = pygame.Rect(center_x - 220, 498, 440, 46)
                if count_rect.collidepoint(pos):
                    self.handle_keydown(
                        pygame.K_DOWN if x < center_x else pygame.K_UP
                    )
                    return

            if x < center_x - 180:
                self.handle_keydown(pygame.K_LEFT)
                return
            if x > center_x + 180:
                self.handle_keydown(pygame.K_RIGHT)
                return

            if 430 <= y <= 490:
                button_width = 128
                total_width = len(self.ANIM_CATEGORIES) * button_width - 10
                start_x = center_x - total_width // 2
                for index in range(len(self.ANIM_CATEGORIES)):
                    button_rect = pygame.Rect(
                        start_x + index * button_width,
                        455,
                        118,
                        32,
                    )
                    if button_rect.collidepoint(pos):
                        self.handle_keydown(pygame.K_1 + index)
                        return

            self.handle_keydown(pygame.K_RETURN)
            return

        elif self.state == self.STATE_PLAYING and IS_ANDROID:
            for key, rect in self._touch_game_buttons().items():
                if rect.collidepoint(pos):
                    self.handle_keydown(key)
                    return

        elif self.state in (self.STATE_GAMEOVER, self.STATE_VICTORY):
            self.handle_keydown(pygame.K_SPACE)

    @staticmethod
    def _touch_game_buttons() -> Dict[int, pygame.Rect]:
        """Zones tactiles du pavé directionnel, du tir et du retour menu."""
        size = 58
        dpad_x = 112
        dpad_y = SCREEN_HEIGHT - 116
        attack_rect = pygame.Rect(SCREEN_WIDTH - 154, SCREEN_HEIGHT - 176, 112, 112)
        return {
            pygame.K_UP: pygame.Rect(dpad_x - size // 2, dpad_y - 66, size, size),
            pygame.K_LEFT: pygame.Rect(dpad_x - 66, dpad_y - size // 2, size, size),
            pygame.K_RIGHT: pygame.Rect(dpad_x + 8, dpad_y - size // 2, size, size),
            pygame.K_DOWN: pygame.Rect(dpad_x - size // 2, dpad_y + 8, size, size),
            pygame.K_SPACE: attack_rect,
            pygame.K_ESCAPE: pygame.Rect(SCREEN_WIDTH - 108, 72, 92, 48),
        }

    def render_touch_controls(self) -> None:
        """Dessine les commandes tactiles pour les téléphones et tablettes."""
        labels = {
            pygame.K_UP: "▲",
            pygame.K_LEFT: "◀",
            pygame.K_RIGHT: "▶",
            pygame.K_DOWN: "▼",
            pygame.K_SPACE: "TIR",
            pygame.K_ESCAPE: "MENU",
        }
        for key, rect in self._touch_game_buttons().items():
            color = (57, 255, 20, 125) if key != pygame.K_SPACE else (255, 120, 20, 150)
            button = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(button, color, button.get_rect(), border_radius=14)
            pygame.draw.rect(
                button,
                (240, 255, 240, 220),
                button.get_rect(),
                2,
                border_radius=14,
            )
            self.screen.blit(button, rect)
            label = self.font_hud.render(labels[key], True, COLOR_TEXT_WHITE)
            self.screen.blit(label, label.get_rect(center=rect.center))

    def handle_keydown(self, key: int) -> None:
        """Gère les contrôles clavier selon l'état actuel."""
        if key == pygame.K_ESCAPE:
            self.enemy_move_timer_ms = 0
            self.state = self.STATE_MENU
            return

        if self.state == self.STATE_TITLE:
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self.state = self.STATE_MENU

        elif self.state == self.STATE_MENU:
            if key in (pygame.K_UP, pygame.K_z):
                self.menu_index = (self.menu_index - 1) % len(self.MENU_OPTIONS)
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.menu_index = (self.menu_index + 1) % len(self.MENU_OPTIONS)
            elif key in (pygame.K_2, pygame.K_KP2):
                self.state = self.STATE_CHAR_SELECT
            elif key in (pygame.K_3, pygame.K_KP3):
                self.state = self.STATE_MAP_SELECT
            elif key in (pygame.K_4, pygame.K_KP4):
                self.state = self.STATE_MONSTER_SELECT
            elif key in (pygame.K_SPACE, pygame.K_RETURN):
                if self.menu_index == 0:  # JOUER
                    self.enemy_move_timer_ms = 0
                    self.state = self.STATE_PLAYING
                elif self.menu_index == 1:  # CHOIX DU HÉROS
                    self.state = self.STATE_CHAR_SELECT
                elif self.menu_index == 2:  # CHOIX DE LA CARTE
                    self.state = self.STATE_MAP_SELECT
                elif self.menu_index == 3:  # CHOIX DU MONSTRE
                    self.state = self.STATE_MONSTER_SELECT
                elif self.menu_index == 4:  # QUITTER
                    pygame.quit()
                    sys.exit()
        elif self.state == self.STATE_CHAR_SELECT:
            if key in (pygame.K_LEFT, pygame.K_q):
                self.char_index = (self.char_index - 1) % len(self.char_list)
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.char_index = (self.char_index + 1) % len(self.char_list)
            elif key in (pygame.K_1, pygame.K_KP1):
                self.char_anim_mode = 0  # REPOS
            elif key in (pygame.K_2, pygame.K_KP2):
                self.char_anim_mode = 1  # MARCHE
            elif key in (pygame.K_3, pygame.K_KP3):
                self.char_anim_mode = 2  # ATTAQUE
            elif key in (pygame.K_4, pygame.K_KP4):
                self.char_anim_mode = 3  # DÉGÂTS
            elif key in (pygame.K_5, pygame.K_KP5):
                self.char_anim_mode = 4  # MORT
            elif key == pygame.K_TAB:
                self.char_anim_mode = (self.char_anim_mode + 1) % len(self.ANIM_CATEGORIES)
            elif key in (pygame.K_SPACE, pygame.K_RETURN):
                self.load_selected_character()
                self.state = self.STATE_MENU
            elif key == pygame.K_ESCAPE:
                self.state = self.STATE_MENU

        elif self.state == self.STATE_MAP_SELECT:
            if key in (pygame.K_LEFT, pygame.K_q):
                self.map_index = (self.map_index - 1) % len(self.map_list)
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.map_index = (self.map_index + 1) % len(self.map_list)
            elif key in (pygame.K_SPACE, pygame.K_RETURN):
                self.load_selected_map()
                self.render_mode = "BLOCKS"
                self.state = self.STATE_MENU
            elif key == pygame.K_ESCAPE:
                self.state = self.STATE_MENU

        elif self.state == self.STATE_MONSTER_SELECT:
            if key in (pygame.K_LEFT, pygame.K_q):
                self.monster_index = (self.monster_index - 1) % len(self.monster_list)
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.monster_index = (self.monster_index + 1) % len(self.monster_list)
            elif key == pygame.K_UP:
                self.enemy_count = min(self.enemy_count + 1, self.MAX_ENEMIES)
                self.game.set_enemy_count(self.enemy_count)
            elif key == pygame.K_DOWN:
                self.enemy_count = max(self.enemy_count - 1, 1)
                self.game.set_enemy_count(self.enemy_count)
            elif key in (pygame.K_1, pygame.K_KP1):
                self.monster_anim_mode = 0  # REPOS
            elif key in (pygame.K_2, pygame.K_KP2):
                self.monster_anim_mode = 1  # MARCHE
            elif key in (pygame.K_3, pygame.K_KP3):
                self.monster_anim_mode = 2  # ATTAQUE
            elif key in (pygame.K_4, pygame.K_KP4):
                self.monster_anim_mode = 3  # DÉGÂTS
            elif key in (pygame.K_5, pygame.K_KP5):
                self.monster_anim_mode = 4  # MORT
            elif key == pygame.K_TAB:
                self.monster_anim_mode = (self.monster_anim_mode + 1) % len(self.ANIM_CATEGORIES)
            elif key in (pygame.K_SPACE, pygame.K_RETURN):
                self.game.set_enemy_count(self.enemy_count)
                self.load_selected_monster()
                self.state = self.STATE_MENU
            elif key == pygame.K_ESCAPE:
                self.state = self.STATE_MENU

        elif self.state == self.STATE_PLAYING:
            if key == pygame.K_ESCAPE:
                self.state = self.STATE_MENU
                self.enemy_move_timer_ms = 0
                return

            # Si la séquence de mort est en cours, verrouiller les contrôles
            if self.death_timer > 0:
                return

            # Touche d'attaque / tir laser
            if key in (pygame.K_SPACE, pygame.K_j, pygame.K_f):
                self.trigger_attack()
                return

            # Touches de test d'animation : [H] pour Dégâts, [K] pour Mort
            if key == pygame.K_h:
                self.trigger_damage()
                return
            elif key == pygame.K_k:
                self.trigger_death()
                return
            elif key == pygame.K_m:
                # Faire défiler les cartes illustrées (Donjon, Maroc, Naruto, etc.)
                if self.map_list:
                    self.map_index = (self.map_index + 1) % len(self.map_list)
                    self.load_selected_map()
                    self.render_mode = "BLOCKS"
                    map_name = self._format_map_name(self.map_list[self.map_index])
                    self.floating_texts.append({
                        "text": f"CARTE : {map_name.upper()}",
                        "x": float(SCREEN_WIDTH // 2 - 120),
                        "y": 80.0,
                        "color": (0, 240, 255),
                        "life": 50,
                    })
                return
            elif key == pygame.K_l:
                self.game.advance_level()
                self.enemy_move_timer_ms = 0
                lvl_num = self.game.level_number
                if self.game.player:
                    self.fallback_player_pos = list(self.game.player.position)
                self.floating_texts.append({
                    "text": f"NIVEAU {lvl_num} CHARGÉ !",
                    "x": float(SCREEN_WIDTH // 2 - 80),
                    "y": 80.0,
                    "color": (255, 220, 40),
                    "life": 50,
                })
                return
            elif key == pygame.K_t:
                # Basculer entre les 3 modes : MAP_HD -> BLOCKS (tuiles) -> COLORS (grille tactique)
                modes = ["MAP_HD", "BLOCKS", "COLORS"]
                curr_idx = modes.index(self.render_mode) if self.render_mode in modes else 0
                self.render_mode = modes[(curr_idx + 1) % len(modes)]
                mode_names = {"MAP_HD": "CARTE ILLUSTRÉE HD", "BLOCKS": "TUILES MODULAIRES", "COLORS": "GRILLE COULEURS"}
                self.floating_texts.append({
                    "text": f"VUE : {mode_names.get(self.render_mode, self.render_mode)}",
                    "x": float(SCREEN_WIDTH // 2 - 100),
                    "y": 80.0,
                    "color": (57, 255, 20),
                    "life": 45,
                })
                return
            elif key == pygame.K_g:
                # Activer/Désactiver l'affichage de la grille tactique
                self.show_grid = not self.show_grid
                return

            action = None
            if key in (pygame.K_z, pygame.K_UP):
                action = "UP"
            elif key in (pygame.K_s, pygame.K_DOWN):
                action = "DOWN"
            elif key in (pygame.K_q, pygame.K_LEFT):
                action = "LEFT"
            elif key in (pygame.K_d, pygame.K_RIGHT):
                action = "RIGHT"

            if action:
                self.player_dir = action
                self.player_walk_idx = (self.player_walk_idx + 1) % 10

                previous_level = self.game.level_number
                self.game.step(action)

                current_lives = self.fallback_lives
                if self.game.player and hasattr(self.game.player, "lives"):
                    current_lives = self.game.player.lives

                if self.game.level_number != previous_level:
                    self.fallback_player_pos = list(self.game.player.position)
                    self.previous_lives = current_lives
                    lvl_num = self.game.level_number
                    self.floating_texts.append({
                        "text": f"NIVEAU {lvl_num} ATTEINT !",
                        "x": float(SCREEN_WIDTH // 2 - 90),
                        "y": 80.0,
                        "color": (57, 255, 20),
                        "life": 60,
                    })
                elif current_lives < self.previous_lives:
                    if current_lives > 0:
                        self.trigger_damage()
                    else:
                        self.trigger_death()

                self.previous_lives = current_lives
                if self.game.is_game_over() and self.death_timer == 0:
                    self.trigger_death()
                elif self.game.is_victory():
                    self.state = self.STATE_VICTORY

        elif self.state in (self.STATE_GAMEOVER, self.STATE_VICTORY):
            if key in (pygame.K_SPACE, pygame.K_r, pygame.K_RETURN):
                self.game.reset()
                self.enemy_move_timer_ms = 0
                self.fallback_player_pos = [1, 1]
                self.fallback_lives = 3
                self.previous_lives = 3
                self.damage_timer = 0
                self.death_timer = 0
                self.state = self.STATE_MENU
            elif key == pygame.K_ESCAPE:
                self.damage_timer = 0
                self.death_timer = 0
                self.state = self.STATE_MENU
                self.state = self.STATE_MENU

    # -------------------------------------------------------------------------
    # Rendu des Écrans
    # -------------------------------------------------------------------------

    def render_title(self) -> None:
        """Affiche le magnifique écran d'accueil d'arcade."""
        if self.assets.title_screen:
            self.screen.blit(self.assets.title_screen, (0, 0))
        else:
            self.screen.fill(COLOR_BG)
            txt = self.font_title.render("MAZE HUNTER", True, COLOR_TEXT_NEON)
            self.screen.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, 180))

        # Invite de démarrage centrée, avec une ombre néon.
        if (self.anim_tick // 30) % 2 == 0:
            prompt = self.font_start.render(
                "PRESS SPACE OR ENTER TO START",
                True,
                COLOR_TEXT_GREEN,
            )
            rect = prompt.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 135))
            shadow = self.font_start.render(
                "PRESS SPACE OR ENTER TO START",
                True,
                COLOR_BG,
            )
            self.screen.blit(shadow, rect.move(3, 3))
            self.screen.blit(prompt, rect)

    def render_menu(self) -> None:
        """Affiche le Menu Principal interactif avec options et aperçu du héros sélectionné."""
        if self.assets.menu_bg:
            self.screen.blit(self.assets.menu_bg, (0, 0))
        elif self.assets.title_screen:
            self.screen.blit(self.assets.title_screen, (0, 0))
            dark_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            dark_overlay.fill((7, 8, 13, 215))
            self.screen.blit(dark_overlay, (0, 0))
        else:
            self.screen.fill(COLOR_BG)

        # 1. Titre du Jeu
        t_glow = self.font_title.render("MAZE HUNTER", True, COLOR_WALL_OUTLINE)
        self.screen.blit(t_glow, (SCREEN_WIDTH // 2 - t_glow.get_width() // 2, 55))
        sub_t = self.font_hud.render("★ MINI PROJET POO — ÉDITION ARCADE ★", True, COLOR_TEXT_ORANGE)
        self.screen.blit(sub_t, (SCREEN_WIDTH // 2 - sub_t.get_width() // 2, 115))

        # 2. Options du Menu (6 options compactes et fluides)
        start_y = 155
        for idx, option in enumerate(self.MENU_OPTIONS):
            is_selected = (idx == self.menu_index)
            opt_y = start_y + idx * 46
            opt_rect = pygame.Rect(SCREEN_WIDTH // 2 - 220, opt_y, 440, 40)

            if is_selected:
                pygame.draw.rect(self.screen, (15, 35, 25), opt_rect, border_radius=8)
                pygame.draw.rect(self.screen, COLOR_WALL_OUTLINE, opt_rect, 2, border_radius=8)
                txt_color = COLOR_WALL_TOP
                cursor = "▶ " if (self.anim_tick // 20) % 2 == 0 else "▷ "
                label = f"{cursor} {option} {cursor[::-1]}"
            else:
                pygame.draw.rect(self.screen, (12, 16, 24), opt_rect, border_radius=8)
                pygame.draw.rect(self.screen, (30, 40, 55), opt_rect, 1, border_radius=8)
                txt_color = (180, 195, 210)
                label = option

            opt_surf = self.font_hud.render(label, True, txt_color)
            self.screen.blit(opt_surf, opt_surf.get_rect(center=opt_rect.center))

        # 3. Tableau de Bord Récapitulatif : Héros | Carte | Monstre
        dash_w = 260
        dash_h = 100
        dash_y = 455
        gap = 20
        total_w = 3 * dash_w + 2 * gap
        start_dx = SCREEN_WIDTH // 2 - total_w // 2

        # Carte 1 : Héros Actif
        c1_rect = pygame.Rect(start_dx, dash_y, dash_w, dash_h)
        pygame.draw.rect(self.screen, (10, 15, 24), c1_rect, border_radius=10)
        pygame.draw.rect(self.screen, (57, 255, 20), c1_rect, 1, border_radius=10)
        char_file = self.char_list[self.char_index]
        prev_icon = self.get_char_preview(char_file, (65, 65))
        if prev_icon:
            self.screen.blit(prev_icon, (c1_rect.x + 12, c1_rect.y + 18))
        lbl1 = self.font_hud.render("HÉROS :", True, (57, 255, 20))
        self.screen.blit(lbl1, (c1_rect.x + 85, c1_rect.y + 18))
        name1 = self.font_retro.render(self._format_char_name(char_file)[:15], True, (240, 245, 255))
        self.screen.blit(name1, (c1_rect.x + 85, c1_rect.y + 44))
        tip1 = self.font_retro.render("[2] Changer", True, (110, 130, 150))
        self.screen.blit(tip1, (c1_rect.x + 85, c1_rect.y + 68))

        # Carte 2 : Carte Active
        c2_rect = pygame.Rect(start_dx + dash_w + gap, dash_y, dash_w, dash_h)
        pygame.draw.rect(self.screen, (10, 15, 24), c2_rect, border_radius=10)
        pygame.draw.rect(self.screen, (0, 210, 255), c2_rect, 1, border_radius=10)
        map_file = self.map_list[self.map_index]
        prev_map = self.get_map_preview(map_file, (65, 65))
        if prev_map:
            self.screen.blit(prev_map, (c2_rect.x + 12, c2_rect.y + 18))
        lbl2 = self.font_hud.render("CARTE :", True, (0, 210, 255))
        self.screen.blit(lbl2, (c2_rect.x + 85, c2_rect.y + 18))
        name2 = self.font_retro.render(self._format_map_name(map_file)[:15], True, (240, 245, 255))
        self.screen.blit(name2, (c2_rect.x + 85, c2_rect.y + 44))
        tip2 = self.font_retro.render("[3] Changer", True, (110, 130, 150))
        self.screen.blit(tip2, (c2_rect.x + 85, c2_rect.y + 68))

        # Carte 3 : Monstre Actif
        c3_rect = pygame.Rect(start_dx + 2 * (dash_w + gap), dash_y, dash_w, dash_h)
        pygame.draw.rect(self.screen, (10, 15, 24), c3_rect, border_radius=10)
        pygame.draw.rect(self.screen, (255, 120, 20), c3_rect, 1, border_radius=10)
        mon_file = self.monster_list[self.monster_index]
        prev_mon = self.get_monster_preview(mon_file, (65, 65))
        if prev_mon:
            self.screen.blit(prev_mon, (c3_rect.x + 12, c3_rect.y + 18))
        lbl3 = self.font_hud.render("MONSTRE :", True, (255, 120, 20))
        self.screen.blit(lbl3, (c3_rect.x + 85, c3_rect.y + 18))
        name3 = self.font_retro.render(self._format_monster_name(mon_file)[:15], True, (240, 245, 255))
        self.screen.blit(name3, (c3_rect.x + 85, c3_rect.y + 44))
        tip3 = self.font_retro.render("[4] Changer", True, (110, 130, 150))
        self.screen.blit(tip3, (c3_rect.x + 85, c3_rect.y + 68))

        # Indication bas de page
        nav_tip = self.font_retro.render(
            "TOUCHEZ UNE OPTION POUR LA SÉLECTIONNER  |  Z / S + ENTRÉE",
            True,
            (140, 160, 180),
        )
        self.screen.blit(nav_tip, nav_tip.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 35)))

    def render_char_select(self) -> None:
        """Affiche le carrousel interactif de sélection parmi tous les héros disponibles."""
        self.screen.fill(COLOR_BG)

        # Titre
        t = self.font_title.render("SÉLECTION DU HÉROS", True, COLOR_WALL_OUTLINE)
        self.screen.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 40))

        total_chars = len(self.char_list)
        char_file = self.char_list[self.char_index]
        char_name = self._format_char_name(char_file)

        center_x = SCREEN_WIDTH // 2
        center_y = 280

        # Carte centrale
        card_rect = pygame.Rect(center_x - 170, center_y - 150, 340, 320)
        pygame.draw.rect(self.screen, (12, 18, 28), card_rect, border_radius=16)
        pygame.draw.rect(self.screen, COLOR_WALL_OUTLINE, card_rect, 3, border_radius=16)

        # Grand sprite d'aperçu centré dynamique avec animation sélectionnée
        anim_cat = self.ANIM_CATEGORIES[self.char_anim_mode]
        anim_speed = 10 if anim_cat in ("IDLE", "WALK") else 14
        frame_idx = (self.anim_tick // anim_speed)

        preview_surf = self.get_char_preview(char_file, (140, 140), anim_cat, frame_idx)
        if preview_surf:
            prev_rect = preview_surf.get_rect(center=(center_x, center_y - 30))
            cat_color = self.ANIM_LABELS[anim_cat][1]
            pygame.draw.ellipse(self.screen, cat_color, (center_x - 50, center_y + 40, 100, 16), 2)

            # Si animation dégâts : clignotement / flash rouge d'impact
            if anim_cat == "DAMAGE" and (self.anim_tick // 4) % 2 == 0:
                p_copy = preview_surf.copy()
                overlay = pygame.Surface(p_copy.get_size(), pygame.SRCALPHA)
                overlay.fill((255, 40, 40, 110))
                p_copy.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
                self.screen.blit(p_copy, prev_rect)
            else:
                self.screen.blit(preview_surf, prev_rect)

        # Nom du héros
        name_surf = self.font_hud.render(char_name, True, (255, 230, 60))
        self.screen.blit(name_surf, name_surf.get_rect(center=(center_x, center_y + 90)))

        # Compteur (ex: < HÉROS 5 / 23 >)
        count_str = f"◄   HÉROS {self.char_index + 1} / {total_chars}   ►"
        count_surf = self.font_retro.render(count_str, True, COLOR_WALL_TOP)
        self.screen.blit(count_surf, count_surf.get_rect(center=(center_x, center_y + 125)))

        # Cartes latérales fantômes (précédent et suivant)
        prev_idx = (self.char_index - 1) % total_chars
        next_idx = (self.char_index + 1) % total_chars

        prev_p = self.get_char_preview(self.char_list[prev_idx], (85, 85))
        if prev_p:
            prev_p.set_alpha(110)
            self.screen.blit(prev_p, (center_x - 300, center_y - 45))
            p_name = self.font_retro.render(self._format_char_name(self.char_list[prev_idx])[:15], True, (90, 110, 130))
            self.screen.blit(p_name, p_name.get_rect(center=(center_x - 260, center_y + 60)))

        next_p = self.get_char_preview(self.char_list[next_idx], (85, 85))
        if next_p:
            next_p.set_alpha(110)
            self.screen.blit(next_p, (center_x + 220, center_y - 45))
            n_name = self.font_retro.render(self._format_char_name(self.char_list[next_idx])[:15], True, (90, 110, 130))
            self.screen.blit(n_name, n_name.get_rect(center=(center_x + 260, center_y + 60)))

        # Boutons interactifs des 5 animations du héros (Repos, Marche, Attaque, Dégâts, Mort)
        btn_y = center_y + 175
        btn_w = 118
        btn_h = 32
        total_w = len(self.ANIM_CATEGORIES) * (btn_w + 10) - 10
        start_bx = center_x - total_w // 2

        for b_idx, cat in enumerate(self.ANIM_CATEGORIES):
            bx = start_bx + b_idx * (btn_w + 10)
            b_rect = pygame.Rect(bx, btn_y, btn_w, btn_h)
            is_active = (b_idx == self.char_anim_mode)
            label, col = self.ANIM_LABELS[cat]

            if is_active:
                pygame.draw.rect(self.screen, (20, 35, 45), b_rect, border_radius=6)
                pygame.draw.rect(self.screen, col, b_rect, 2, border_radius=6)
                txt_col = col
            else:
                pygame.draw.rect(self.screen, (12, 16, 24), b_rect, border_radius=6)
                pygame.draw.rect(self.screen, (30, 42, 58), b_rect, 1, border_radius=6)
                txt_col = (130, 150, 170)

            t_surf = self.font_retro.render(label, True, txt_col)
            self.screen.blit(t_surf, t_surf.get_rect(center=b_rect.center))

        # Instructions de validation
        tip_box = pygame.Rect(center_x - 360, SCREEN_HEIGHT - 110, 720, 60)
        pygame.draw.rect(self.screen, (10, 14, 20), tip_box, border_radius=8)
        pygame.draw.rect(self.screen, (35, 50, 70), tip_box, 1, border_radius=8)

        inst1 = self.font_hud.render(
            "TOUCHEZ LES CÔTÉS / Q-D : CHOISIR LE HÉROS",
            True,
            COLOR_TEXT_ORANGE,
        )
        inst2 = self.font_retro.render(
            "TOUCHEZ LE BAS POUR VALIDER  |  [ÉCHAP] MENU",
            True,
            (140, 160, 180),
        )
        self.screen.blit(inst1, inst1.get_rect(center=(center_x, SCREEN_HEIGHT - 92)))
        self.screen.blit(inst2, inst2.get_rect(center=(center_x, SCREEN_HEIGHT - 68)))

    def render_map_select(self) -> None:
        """Affiche le carrousel interactif de sélection parmi toutes les cartes disponibles dans assets/sprites/maps/."""
        self.screen.fill(COLOR_BG)

        # Titre
        t = self.font_title.render("SÉLECTION DE LA CARTE", True, (0, 220, 255))
        self.screen.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 40))

        total_maps = len(self.map_list)
        map_file = self.map_list[self.map_index]
        map_name = self._format_map_name(map_file)

        center_x = SCREEN_WIDTH // 2
        center_y = 310

        # Carte centrale
        card_rect = pygame.Rect(center_x - 180, center_y - 180, 360, 360)
        pygame.draw.rect(self.screen, (12, 18, 28), card_rect, border_radius=16)
        pygame.draw.rect(self.screen, (0, 220, 255), card_rect, 3, border_radius=16)

        # Grand aperçu de la carte
        prev_map = self.get_map_preview(map_file, (240, 240))
        if prev_map:
            prev_rect = prev_map.get_rect(center=(center_x, center_y - 35))
            self.screen.blit(prev_map, prev_rect)
            pygame.draw.rect(self.screen, (0, 180, 220), prev_rect, 2)

        # Nom de la carte
        name_surf = self.font_hud.render(map_name, True, (255, 230, 60))
        self.screen.blit(name_surf, name_surf.get_rect(center=(center_x, center_y + 115)))

        # Compteur (ex: < CARTE 1 / 3 >)
        count_str = f"◄   CARTE {self.map_index + 1} / {total_maps}   ►"
        count_surf = self.font_retro.render(count_str, True, COLOR_WALL_TOP)
        self.screen.blit(count_surf, count_surf.get_rect(center=(center_x, center_y + 145)))

        # Cartes latérales fantômes (précédent et suivant)
        prev_idx = (self.map_index - 1) % total_maps
        next_idx = (self.map_index + 1) % total_maps

        prev_m = self.get_map_preview(self.map_list[prev_idx], (130, 130))
        if prev_m:
            prev_m.set_alpha(110)
            self.screen.blit(prev_m, (center_x - 340, center_y - 65))
            p_name = self.font_retro.render(self._format_map_name(self.map_list[prev_idx])[:15], True, (90, 110, 130))
            self.screen.blit(p_name, p_name.get_rect(center=(center_x - 275, center_y + 85)))

        next_m = self.get_map_preview(self.map_list[next_idx], (130, 130))
        if next_m:
            next_m.set_alpha(110)
            self.screen.blit(next_m, (center_x + 210, center_y - 65))
            n_name = self.font_retro.render(self._format_map_name(self.map_list[next_idx])[:15], True, (90, 110, 130))
            self.screen.blit(n_name, n_name.get_rect(center=(center_x + 275, center_y + 85)))

        # Instructions
        tip_box = pygame.Rect(center_x - 360, SCREEN_HEIGHT - 100, 720, 55)
        pygame.draw.rect(self.screen, (10, 14, 20), tip_box, border_radius=8)
        pygame.draw.rect(self.screen, (35, 50, 70), tip_box, 1, border_radius=8)

        inst1 = self.font_hud.render(
            "TOUCHEZ LES CÔTÉS / Q-D : PARCOURIR LES CARTES",
            True,
            COLOR_TEXT_ORANGE,
        )
        inst2 = self.font_retro.render(
            "TOUCHEZ LE BAS POUR VALIDER  |  [ÉCHAP] MENU",
            True,
            (140, 160, 180),
        )
        self.screen.blit(inst1, inst1.get_rect(center=(center_x, SCREEN_HEIGHT - 82)))
        self.screen.blit(inst2, inst2.get_rect(center=(center_x, SCREEN_HEIGHT - 60)))

    def render_monster_select(self) -> None:
        """Affiche le carrousel interactif de sélection parmi tous les monstres disponibles dans assets/sprites/monsters/."""
        self.screen.fill(COLOR_BG)

        # Titre
        t = self.font_title.render("SÉLECTION DU MONSTRE", True, (255, 60, 60))
        self.screen.blit(t, (SCREEN_WIDTH // 2 - t.get_width() // 2, 40))

        total_mons = len(self.monster_list)
        mon_file = self.monster_list[self.monster_index]
        mon_name = self._format_monster_name(mon_file)

        center_x = SCREEN_WIDTH // 2
        center_y = 280

        # Carte centrale
        card_rect = pygame.Rect(center_x - 170, center_y - 150, 340, 320)
        pygame.draw.rect(self.screen, (12, 18, 28), card_rect, border_radius=16)
        pygame.draw.rect(self.screen, (255, 60, 60), card_rect, 3, border_radius=16)

        # Sprite animé centré dynamique
        anim_cat = self.ANIM_CATEGORIES[self.monster_anim_mode]
        anim_speed = 10 if anim_cat in ("IDLE", "WALK") else 14
        frame_idx = (self.anim_tick // anim_speed)

        preview_surf = self.get_monster_preview(mon_file, (140, 140), anim_cat, frame_idx)
        if preview_surf:
            prev_rect = preview_surf.get_rect(center=(center_x, center_y - 30))
            cat_color = self.ANIM_LABELS[anim_cat][1]
            pygame.draw.ellipse(self.screen, cat_color, (center_x - 50, center_y + 40, 100, 16), 2)
            self.screen.blit(preview_surf, prev_rect)

        # Nom du monstre
        name_surf = self.font_hud.render(mon_name, True, (255, 230, 60))
        self.screen.blit(name_surf, name_surf.get_rect(center=(center_x, center_y + 90)))

        # Compteur
        count_str = f"◄   MONSTRE {self.monster_index + 1} / {total_mons}   ►"
        count_surf = self.font_retro.render(count_str, True, COLOR_WALL_TOP)
        self.screen.blit(count_surf, count_surf.get_rect(center=(center_x, center_y + 125)))

        # Cartes latérales fantômes (précédent et suivant)
        prev_idx = (self.monster_index - 1) % total_mons
        next_idx = (self.monster_index + 1) % total_mons

        prev_m = self.get_monster_preview(self.monster_list[prev_idx], (85, 85))
        if prev_m:
            prev_m.set_alpha(110)
            self.screen.blit(prev_m, (center_x - 300, center_y - 45))
            p_name = self.font_retro.render(self._format_monster_name(self.monster_list[prev_idx])[:15], True, (90, 110, 130))
            self.screen.blit(p_name, p_name.get_rect(center=(center_x - 260, center_y + 60)))

        next_m = self.get_monster_preview(self.monster_list[next_idx], (85, 85))
        if next_m:
            next_m.set_alpha(110)
            self.screen.blit(next_m, (center_x + 220, center_y - 45))
            n_name = self.font_retro.render(self._format_monster_name(self.monster_list[next_idx])[:15], True, (90, 110, 130))
            self.screen.blit(n_name, n_name.get_rect(center=(center_x + 260, center_y + 60)))

        # Boutons interactifs des animations
        btn_y = center_y + 175
        btn_w = 118
        btn_h = 32
        total_w = len(self.ANIM_CATEGORIES) * (btn_w + 10) - 10
        start_bx = center_x - total_w // 2

        for b_idx, cat in enumerate(self.ANIM_CATEGORIES):
            bx = start_bx + b_idx * (btn_w + 10)
            b_rect = pygame.Rect(bx, btn_y, btn_w, btn_h)
            is_active = (b_idx == self.monster_anim_mode)
            label, col = self.ANIM_LABELS[cat]

            if is_active:
                pygame.draw.rect(self.screen, (35, 20, 25), b_rect, border_radius=6)
                pygame.draw.rect(self.screen, col, b_rect, 2, border_radius=6)
                txt_col = col
            else:
                pygame.draw.rect(self.screen, (12, 16, 24), b_rect, border_radius=6)
                pygame.draw.rect(self.screen, (30, 42, 58), b_rect, 1, border_radius=6)
                txt_col = (130, 150, 170)

            t_surf = self.font_retro.render(label, True, txt_col)
            self.screen.blit(t_surf, t_surf.get_rect(center=b_rect.center))

        count_box = pygame.Rect(center_x - 220, center_y + 218, 440, 46)
        pygame.draw.rect(self.screen, (10, 18, 20), count_box, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_TEXT_NEON, count_box, 2, border_radius=8)
        count_text = self.font_hud.render(
            f"ENNEMIS PAR NIVEAU : {self.enemy_count}",
            True,
            COLOR_TEXT_NEON,
        )
        self.screen.blit(count_text, count_text.get_rect(center=count_box.center))
        minus = self.font_hud.render("−", True, COLOR_TEXT_WHITE)
        plus = self.font_hud.render("+", True, COLOR_TEXT_WHITE)
        self.screen.blit(minus, minus.get_rect(center=(count_box.left + 28, count_box.centery)))
        self.screen.blit(plus, plus.get_rect(center=(count_box.right - 28, count_box.centery)))

        # Instructions
        tip_box = pygame.Rect(center_x - 360, SCREEN_HEIGHT - 110, 720, 60)
        pygame.draw.rect(self.screen, (10, 14, 20), tip_box, border_radius=8)
        pygame.draw.rect(self.screen, (35, 50, 70), tip_box, 1, border_radius=8)

        inst1 = self.font_hud.render(
            "TOUCHEZ LES CÔTÉS : MONSTRE  |  − / + : NOMBRE D'ENNEMIS",
            True,
            COLOR_TEXT_ORANGE,
        )
        inst2 = self.font_retro.render(
            "TOUCHEZ LE BAS POUR VALIDER  |  [ÉCHAP] MENU",
            True,
            (140, 160, 180),
        )
        self.screen.blit(inst1, inst1.get_rect(center=(center_x, SCREEN_HEIGHT - 92)))
        self.screen.blit(inst2, inst2.get_rect(center=(center_x, SCREEN_HEIGHT - 68)))

    def render_game_over(self) -> None:
        """Affiche l'écran dramatique de Game Over."""
        if self.assets.game_over_screen:
            self.screen.blit(self.assets.game_over_screen, (0, 0))
        else:
            self.screen.fill((10, 0, 5))
            txt = self.font_title.render("GAME OVER", True, (255, 30, 30))
            self.screen.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, 200))

        if (self.anim_tick // 30) % 2 == 0:
            sub = self.font_hud.render("APPUYEZ SUR [R] OU [ESPACE] POUR RECOMMENCER", True, COLOR_TEXT_WHITE)
            rect = sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
            self.screen.blit(sub, rect)

    def render_victory(self) -> None:
        """Affiche l'écran de triomphe avec le héros et le high score."""
        if self.assets.victory_screen:
            self.screen.blit(self.assets.victory_screen, (0, 0))
        else:
            self.screen.fill((5, 20, 15))
            txt = self.font_title.render("VICTORY !", True, COLOR_WALL_TOP)
            self.screen.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, 180))

        if (self.anim_tick // 30) % 2 == 0:
            sub = self.font_hud.render("APPUYEZ SUR [ESPACE] POUR REJOUER", True, COLOR_TEXT_NEON)
            rect = sub.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 60))
            self.screen.blit(sub, rect)

    def _draw_locked_door(self, x: int, y: int, cell_size: int) -> None:
        if self.assets.locked_door:
            door = pygame.transform.smoothscale(
                self.assets.locked_door,
                (cell_size, cell_size),
            )
            self.screen.blit(door, (x, y))
            return

        rect = pygame.Rect(x + 4, y + 3, cell_size - 8, cell_size - 6)
        pygame.draw.rect(self.screen, (82, 47, 31), rect, border_radius=4)
        pygame.draw.rect(self.screen, (155, 119, 76), rect, 2, border_radius=4)
        pygame.draw.line(self.screen, (180, 155, 108), (rect.left + 2, rect.centery), (rect.right - 2, rect.centery), 3)
        pygame.draw.circle(self.screen, (235, 190, 56), rect.center, max(3, cell_size // 8))

    def render_game(self) -> None:
        """Rendu complet de la partie : HUD Arcade, Labyrinthe Néon et Vrais Sprites."""
        self.screen.fill(COLOR_BG)

        # 1. Dessiner le HUD Supérieur
        self.render_hud()

        # 2. Calcul des dimensions et centrage de la grille
        maze = self.game.maze
        if not maze:
            return

        hud_height = 70
        available_w = SCREEN_WIDTH - 40
        available_h = SCREEN_HEIGHT - hud_height - 30

        cell_size = min(available_w // maze.width, available_h // maze.height, 46)
        start_x = (SCREEN_WIDTH - (cell_size * maze.width)) // 2
        start_y = hud_height + (available_h - (cell_size * maze.height)) // 2

        # 3. Déterminer et dessiner la carte selon le mode choisi (MAP_HD ou TILES)
        map_bg = self.assets.current_map_bg
        if map_bg is None and self.map_list:
            self.load_selected_map()
            map_bg = self.assets.current_map_bg

        if self.render_mode == "MAP_HD" and map_bg is not None:
            # Mode Carte Illustrée Complète HD
            scaled_map = pygame.transform.smoothscale(map_bg, (maze.width * cell_size, maze.height * cell_size))
            self.screen.blit(scaled_map, (start_x, start_y))

            map_file = self.map_list[self.map_index] if self.map_list else ""
            theme_color = (255, 180, 50) if ("castle" in map_file.lower() or "donjon" in map_file.lower()) else (0, 220, 255)
            pygame.draw.rect(self.screen, theme_color, (start_x - 2, start_y - 2, maze.width * cell_size + 4, maze.height * cell_size + 4), 2, border_radius=4)

            if self.show_grid:
                grid_surf = pygame.Surface((maze.width * cell_size, maze.height * cell_size), pygame.SRCALPHA)
                for r in range(maze.height):
                    for c in range(maze.width):
                        gx = c * cell_size
                        gy = r * cell_size
                        c_char = maze.get_cell((r, c)) if hasattr(maze, "get_cell") else "."
                        if c_char == "#":
                            grid_surf.fill((0, 0, 0, 75), (gx, gy, cell_size, cell_size))
                        else:
                            pygame.draw.rect(grid_surf, (0, 220, 255, 30), (gx, gy, cell_size, cell_size), 1)
                self.screen.blit(grid_surf, (start_x, start_y))

            for r in range(maze.height):
                for c in range(maze.width):
                    x = start_x + c * cell_size
                    y = start_y + r * cell_size
                    cell_char = maze.get_cell((r, c)) if hasattr(maze, "get_cell") else "."

                    if cell_char == "D":
                        self._draw_locked_door(x, y, cell_size)
                    elif cell_char == "B" and (self.assets.wood_crate or self.assets.metal_box):
                        crate_surf = self.assets.metal_box if ((r + c) % 2 == 1 and self.assets.metal_box) else (self.assets.wood_crate or self.assets.metal_box)
                        scaled_crate = pygame.transform.smoothscale(crate_surf, (cell_size, cell_size))
                        self.screen.blit(scaled_crate, (x, y))
                    elif cell_char == "T" and self.assets.toxic_sludge:
                        s_idx = (self.anim_tick // 20) % len(self.assets.toxic_sludge)
                        scaled_sludge = pygame.transform.smoothscale(self.assets.toxic_sludge[s_idx], (cell_size, cell_size))
                        self.screen.blit(scaled_sludge, (x, y))
                    elif cell_char == "O" and self.assets.neon_pillars:
                        p_idx = (self.anim_tick // 12) % len(self.assets.neon_pillars)
                        scaled_pillar = pygame.transform.smoothscale(self.assets.neon_pillars[p_idx], (cell_size, cell_size))
                        self.screen.blit(scaled_pillar, (x, y))

        elif self.render_mode == "COLORS":
            # Mode Grille en Cases Colorées Pures (Idéal pour screenshot et prompt de référence IA)
            COLOR_MAP_WALL = (18, 22, 34)       # Mur (#) : Bleu Nuit / Noir profond
            COLOR_MAP_PATH = (0, 215, 245)      # Chemin (.) : Cyan Électrique
            COLOR_MAP_CRATE = (255, 140, 20)    # Caisse Obstacle (B) : Orange vif
            COLOR_MAP_SLUDGE = (40, 240, 80)    # Flaque Toxique (T) : Vert Néon Acide
            COLOR_MAP_DOOR = (255, 35, 60)      # Porte Blindée (D) : Rouge Écarlate
            COLOR_MAP_PILLAR = (160, 40, 240)   # Pilier (O) : Violet Électrique

            for r in range(maze.height):
                for c in range(maze.width):
                    x = start_x + c * cell_size
                    y = start_y + r * cell_size
                    rect = pygame.Rect(x, y, cell_size, cell_size)
                    cell_char = maze.get_cell((r, c)) if hasattr(maze, "get_cell") else "#"

                    if cell_char == "#":
                        col = COLOR_MAP_WALL
                        border = (30, 36, 52)
                    elif cell_char == "B":
                        col = COLOR_MAP_CRATE
                        border = (200, 100, 10)
                    elif cell_char == "T":
                        col = COLOR_MAP_SLUDGE
                        border = (25, 180, 50)
                    elif cell_char == "D":
                        col = COLOR_MAP_DOOR
                        border = (190, 20, 40)
                    elif cell_char == "O":
                        col = COLOR_MAP_PILLAR
                        border = (120, 25, 180)
                    else:
                        col = COLOR_MAP_PATH
                        border = (0, 180, 210)

                    pygame.draw.rect(self.screen, col, rect)
                    pygame.draw.rect(self.screen, border, rect, 1)

            pygame.draw.rect(self.screen, (0, 230, 255), (start_x - 2, start_y - 2, maze.width * cell_size + 4, maze.height * cell_size + 4), 2)

        else:
            # Mode BLOCKS : utiliser le tileset modulaire partagé avec main.py.
            for r in range(maze.height):
                for c in range(maze.width):
                    x = start_x + c * cell_size
                    y = start_y + r * cell_size
                    cell_char = maze.get_cell((r, c))
                    if cell_char == "#":
                        tile = self.assets.dungeon_tiles.get_wall_tile_for_maze(maze, r, c)
                    else:
                        tile = self.assets.dungeon_tiles.get_floor_tile(
                            r,
                            c,
                            is_exit=(r, c) == self.game.exit_pos,
                        )
                    self.screen.blit(
                        pygame.transform.smoothscale(tile, (cell_size, cell_size)),
                        (x, y),
                    )

                    if cell_char == "D":
                        self._draw_locked_door(x, y, cell_size)
                    elif cell_char == "B" and (self.assets.wood_crate or self.assets.metal_box):
                        crate_surf = self.assets.metal_box if ((r + c) % 2 == 1 and self.assets.metal_box) else (self.assets.wood_crate or self.assets.metal_box)
                        scaled_crate = pygame.transform.smoothscale(crate_surf, (cell_size, cell_size))
                        self.screen.blit(scaled_crate, (x, y))
                    elif cell_char == "T" and self.assets.toxic_sludge:
                        s_idx = (self.anim_tick // 20) % len(self.assets.toxic_sludge)
                        scaled_sludge = pygame.transform.smoothscale(self.assets.toxic_sludge[s_idx], (cell_size, cell_size))
                        self.screen.blit(scaled_sludge, (x, y))
                    elif cell_char == "O" and self.assets.neon_pillars:
                        p_idx = (self.anim_tick // 12) % len(self.assets.neon_pillars)
                        scaled_pillar = pygame.transform.smoothscale(self.assets.neon_pillars[p_idx], (cell_size, cell_size))
                        self.screen.blit(scaled_pillar, (x, y))

            # Cadre néon d'arcade autour du labyrinthe
            pygame.draw.rect(self.screen, COLOR_WALL_OUTLINE, (start_x - 2, start_y - 2, maze.width * cell_size + 4, maze.height * cell_size + 4), 2, border_radius=4)

        # 4. Afficher la Sortie (Portail Cybernétique)
        if self.game.exit_pos:
            ex_x = start_x + self.game.exit_pos[1] * cell_size
            ex_y = start_y + self.game.exit_pos[0] * cell_size
            if self.render_mode == "COLORS":
                # Carré Magenta / Rose Néon pur pour la sortie
                pygame.draw.rect(self.screen, (220, 40, 255), (ex_x + 3, ex_y + 3, cell_size - 6, cell_size - 6), border_radius=4)
                pygame.draw.rect(self.screen, (255, 255, 255), (ex_x + 3, ex_y + 3, cell_size - 6, cell_size - 6), 2, border_radius=4)
            elif self.assets.portal_frames:
                p_idx = (self.anim_tick // 8) % len(self.assets.portal_frames)
                scaled = pygame.transform.smoothscale(self.assets.portal_frames[p_idx], (cell_size, cell_size))
                self.screen.blit(scaled, (ex_x, ex_y))
            else:
                portal_img = self.assets.items.get("PORTAL")
                if portal_img:
                    scaled = pygame.transform.smoothscale(portal_img, (cell_size, cell_size))
                    self.screen.blit(scaled, (ex_x, ex_y))
                else:
                    pygame.draw.rect(self.screen, (0, 220, 255), (ex_x + 4, ex_y + 4, cell_size - 8, cell_size - 8))

        # 5. Afficher les Clés (Or brillant)
        for kr, kc in self.game.keys_remaining:
            kx = start_x + kc * cell_size
            ky = start_y + kr * cell_size
            if self.render_mode == "COLORS":
                # Cercle Jaune d'Or pur pour la clé
                pygame.draw.circle(self.screen, (255, 220, 0), (kx + cell_size // 2, ky + cell_size // 2), cell_size // 3)
                pygame.draw.circle(self.screen, (255, 255, 255), (kx + cell_size // 2, ky + cell_size // 2), cell_size // 3, 2)
            elif self.assets.key_frames:
                k_idx = (self.anim_tick // 10) % len(self.assets.key_frames)
                scaled = pygame.transform.smoothscale(self.assets.key_frames[k_idx], (int(cell_size * 0.8), int(cell_size * 0.8)))
                self.screen.blit(scaled, (kx + int(cell_size * 0.1), ky + int(cell_size * 0.1)))
            else:
                key_img = self.assets.items.get("KEY")
                if key_img:
                    scaled = pygame.transform.smoothscale(key_img, (int(cell_size * 0.8), int(cell_size * 0.8)))
                    self.screen.blit(scaled, (kx + int(cell_size * 0.1), ky + int(cell_size * 0.1)))
                    self.screen.blit(scaled, (kx + int(cell_size * 0.1), ky + int(cell_size * 0.1)))

        # 6. Afficher les Monstres avec leurs animations réelles !
        # - Hunter (Minotaure cornu des ombres)
        # - Ambusher (Ninja d'ombre violet)
        # - Random (Slime vert toxique)
        for idx, enemy in enumerate(self.game.enemies):
            pos = getattr(enemy, "position", None)
            if not pos:
                continue
            name = getattr(enemy, "name", "Hunter")
            en_type = "Hunter" if "Hunter" in name else ("Ambusher" if "Ambusher" in name else "RandomEnemy")
            en_dict = self.assets.monster_sprites.get(en_type, {})
            is_atk = getattr(enemy, "is_attacking", 0) > 0

            en_x = start_x + pos[1] * cell_size
            en_y = start_y + pos[0] * cell_size

            # Halo sous le monstre
            halo_col = (180, 20, 20) if en_type == "Hunter" else ((120, 30, 180) if en_type == "Ambusher" else (30, 180, 40))
            pygame.draw.ellipse(self.screen, halo_col, (en_x + 4, en_y + cell_size - 8, cell_size - 8, 6), 1)

            # Choisir l'animation : ATTAQUE si en train de frapper, sinon MARCHE / IDLE
            if is_atk and "ATTACK" in en_dict and en_dict["ATTACK"]:
                atk_frames = en_dict["ATTACK"]
                frame_idx = (self.anim_tick // 6) % len(atk_frames)
                sprite = pygame.transform.smoothscale(atk_frames[frame_idx], (cell_size + 6, cell_size + 6))
                self.screen.blit(sprite, (en_x - 3, en_y - 3))
                if self.anim_tick % 3 == 0:
                    glow_col = (255, 60, 30) if en_type == "Hunter" else ((200, 70, 255) if en_type == "Ambusher" else (40, 255, 60))
                    self.spawn_particles(en_x + cell_size // 2, en_y + cell_size // 2, glow_col, 2)
            elif "WALK" in en_dict and en_dict["WALK"]:
                walk_frames = en_dict["WALK"]
                frame_idx = (self.anim_tick // 12 + idx) % len(walk_frames)
                sprite = pygame.transform.smoothscale(walk_frames[frame_idx], (cell_size, cell_size))
                self.screen.blit(sprite, (en_x, en_y))
            else:
                pygame.draw.circle(
                    self.screen, (255, 30, 60),
                    (en_x + cell_size // 2, en_y + cell_size // 2), cell_size // 3
                )

        # 6.5. Afficher les Monstres vaincus en train de mourir (Animation de mort réelle en 3 étapes)
        for de in self.dying_enemies:
            dr, dc = de["pos"]
            dex = start_x + dc * cell_size
            dey = start_y + dr * cell_size
            en_dict = self.assets.monster_sprites.get(de["type"], {})

            t = de["timer"]
            # 45..30 : Pose Hurt / Impact avec flash
            # 30..15 : Pose Chute / Effondrement
            # 15..0  : Pose Au sol / Dissolution en fumée
            if t > 30:
                frames = en_dict.get("HURT", [])
                d_sprite = frames[0] if frames else None
                if (self.anim_tick // 3) % 2 == 0:
                    flash_col = (255, 40, 40) if de["type"] == "Hunter" else ((200, 80, 255) if de["type"] == "Ambusher" else (60, 255, 60))
                    self.spawn_particles(dex + cell_size // 2, dey + cell_size // 2, flash_col, 2)
            elif t > 15:
                frames = en_dict.get("DEATH_FALL", [])
                d_sprite = frames[0] if frames else None
            else:
                frames = en_dict.get("DEATH_GROUND", [])
                d_sprite = frames[0] if frames else None
                if self.anim_tick % 2 == 0:
                    smoke_col = (80, 20, 20) if de["type"] == "Hunter" else ((100, 30, 150) if de["type"] == "Ambusher" else (30, 160, 40))
                    self.spawn_particles(dex + cell_size // 2, dey + cell_size // 2, smoke_col, 3)

            if d_sprite:
                scaled = pygame.transform.smoothscale(d_sprite, (cell_size, cell_size))
                self.screen.blit(scaled, (dex, dey))

        # 7. Afficher le Joueur (Véritable Sprite du Chasseur avec pose de tir)
        p_row, p_col = self.fallback_player_pos
        if self.game.player and hasattr(self.game.player, "position"):
            p_row, p_col = self.game.player.position

        px = start_x + p_col * cell_size
        py = start_y + p_row * cell_size

        # Halo / Ombre lumineuse aux pieds du joueur pour le détacher du sol
        shadow_rect = pygame.Rect(px + 4, py + cell_size - 10, cell_size - 8, 8)
        pygame.draw.ellipse(self.screen, (0, 220, 255), shadow_rect, 1)

        # Choix du sprite selon l'état dynamique : MORT > DÉGÂTS > ATTAQUE > MARCHE/IDLE
        if self.death_timer > 0:
            # Séquence cinématique de mort en 3 temps :
            # 85-55 : Pose de choc / blessure (HURT)
            # 55-25 : Pose de chute (DEATH_FALL)
            # 25-0  : Pose au sol (DEATH_GROUND) avec désintégration de particules
            if self.death_timer > 55:
                hurt_list = self.assets.player_sprites.get("HURT", [])
                p_sprite = hurt_list[0] if hurt_list else None
            elif self.death_timer > 25:
                fall_list = self.assets.player_sprites.get("DEATH_FALL", [])
                p_sprite = fall_list[0] if fall_list else None
            else:
                ground_list = self.assets.player_sprites.get("DEATH_GROUND", [])
                p_sprite = ground_list[0] if ground_list else None
                if self.anim_tick % 3 == 0:
                    self.spawn_particles(px + cell_size // 2, py + cell_size // 2, (255, 60, 30), 4)

            if p_sprite:
                scaled = pygame.transform.smoothscale(p_sprite, (cell_size, cell_size))
                self.screen.blit(scaled, (px, py))

        elif self.damage_timer > 0:
            # Animation de dégâts / coup reçu avec clignotement rouge d'invulnérabilité
            hurt_list = self.assets.player_sprites.get("HURT", [])
            f_idx = (self.anim_tick // 4) % max(1, len(hurt_list))
            p_sprite = hurt_list[f_idx] if hurt_list else None
            if p_sprite:
                scaled = pygame.transform.smoothscale(p_sprite, (cell_size, cell_size))
                if (self.anim_tick // 3) % 2 == 0:
                    overlay = pygame.Surface(scaled.get_size(), pygame.SRCALPHA)
                    overlay.fill((255, 40, 40, 110))
                    scaled.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
                self.screen.blit(scaled, (px, py))

        elif self.is_attacking > 0:
            shoot_sprites = self.assets.player_sprites.get(f"SHOOT_{self.player_dir}", [])
            if shoot_sprites:
                p_sprite = pygame.transform.smoothscale(shoot_sprites[0], (cell_size, cell_size))
                self.screen.blit(p_sprite, (px, py))
            else:
                pygame.draw.circle(self.screen, (0, 255, 255), (px + cell_size // 2, py + cell_size // 2), cell_size // 3)
        else:
            walk_sprites = self.assets.player_sprites.get(self.player_dir, [])
            if walk_sprites:
                p_frame_idx = (self.player_walk_idx) % len(walk_sprites)
                p_sprite = pygame.transform.smoothscale(walk_sprites[p_frame_idx], (cell_size, cell_size))
                self.screen.blit(p_sprite, (px, py))
            else:
                pygame.draw.circle(
                    self.screen, (255, 220, 0),
                    (px + cell_size // 2, py + cell_size // 2), cell_size // 3
                )

        # 8. Afficher les Tirs Laser & Projectiles
        for proj in self.projectiles:
            bx, by = int(proj["x"]), int(proj["y"])
            dr, dc = proj["dr"], proj["dc"]
            tail_x = bx - dc * 16
            tail_y = by - dr * 16
            # Lueur cyan externe
            pygame.draw.line(self.screen, (0, 230, 255), (tail_x, tail_y), (bx, by), 5)
            # Cœur blanc chaud interne
            pygame.draw.line(self.screen, (255, 255, 255), (tail_x, tail_y), (bx, by), 2)
            pygame.draw.circle(self.screen, (255, 255, 255), (bx, by), 4)

        # 9. Afficher les Particules d'Impact & Explosions
        for p in self.particles:
            alpha = p["life"] / p["max_life"]
            s = max(1, int(p["size"] * alpha))
            pygame.draw.circle(self.screen, p["color"], (int(p["x"]), int(p["y"])), s)

        # 10. Afficher les Scores Flottants (+150 PTS)
        for ft in self.floating_texts:
            f_surf = self.font_hud.render(ft["text"], True, ft["color"])
            self.screen.blit(f_surf, (int(ft["x"]), int(ft["y"])))

        if IS_ANDROID:
            self.render_touch_controls()

    def render_hud(self) -> None:
        """Bandeau Arcade supérieur avec Cœurs, Score, Niveau et High Score."""
        # Cadre noir supérieur
        pygame.draw.rect(self.screen, (10, 12, 18), (0, 0, SCREEN_WIDTH, 65))
        pygame.draw.line(self.screen, COLOR_WALL_OUTLINE, (0, 65), (SCREEN_WIDTH, 65), 2)

        # 1. Niveau
        lvl_txt = self.font_hud.render(f"NIVEAU {self.game.level_number}", True, COLOR_TEXT_NEON)
        self.screen.blit(lvl_txt, (25, 20))

        # 2. Vies avec vrais cœurs néon animés (pulsation cardiaque)
        lives = self.fallback_lives
        if self.game.player and hasattr(self.game.player, "lives"):
            lives = self.game.player.lives

        for i in range(max(0, lives)):
            hx = 160 + i * 34
            if self.assets.heart_frames:
                h_idx = (self.anim_tick // 14 + i * 2) % len(self.assets.heart_frames)
                self.screen.blit(self.assets.heart_frames[h_idx], (hx, 18))
            elif "HEART" in self.assets.items:
                self.screen.blit(self.assets.items["HEART"], (hx, 18))
            else:
                txt = self.font_hud.render("❤️", True, (255, 30, 60))
                self.screen.blit(txt, (hx, 20))

        # 3. Score avec pièce dorée animée en rotation 3D
        score_val = self.game.score
        self.high_score = max(self.high_score, score_val)
        if self.assets.coin_frames:
            c_idx = (self.anim_tick // 8) % len(self.assets.coin_frames)
            self.screen.blit(self.assets.coin_frames[c_idx], (SCREEN_WIDTH // 2 - 120, 20))
        elif "COIN" in self.assets.items:
            self.screen.blit(self.assets.items["COIN"], (SCREEN_WIDTH // 2 - 120, 20))
        score_txt = self.font_hud.render(f"SCORE: {score_val:05d}", True, (255, 220, 50))
        self.screen.blit(score_txt, (SCREEN_WIDTH // 2 - 85, 20))

        # 4. Record (High Score)
        high_val = self.high_score
        high_txt = self.font_hud.render(f"RECORD: {high_val:05d}", True, COLOR_TEXT_ORANGE)
        self.screen.blit(high_txt, (SCREEN_WIDTH - 180, 20))

        keys_left = len(self.game.keys_remaining)
        objective = (
            f"CLE A TROUVER: {keys_left}"
            if keys_left
            else "PORTE OUVERTE"
        )
        status = self.font_retro.render(
            f"{objective}  |  ENNEMIS: {len(self.game.enemies)}",
            True,
            (255, 220, 50) if keys_left else COLOR_TEXT_NEON,
        )
        self.screen.blit(status, status.get_rect(center=(SCREEN_WIDTH // 2, 48)))


# -----------------------------------------------------------------------------
# Lancement direct du GUI
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    gui = ArcadeGUI()
    gui.run()
