import os
from typing import Dict, Any, List, Tuple
from src.maze import Maze


class MazeLoader:

    @staticmethod
    def load_from_file(filepath: str) -> Dict[str, Any]:
        """
        Lit un fichier de niveau et renvoie un dictionnaire contenant :
          - 'maze'           : instance de Maze (avec cases mobiles nettoyées en '.')
          - 'player_spawn'   : tuple (r, c) ou None
          - 'enemies'        : liste de tuples (type_str, (r, c))
          - 'exit_pos'       : tuple (r, c) ou None
          - 'keys'           : liste de positions des clés
          - 'doors'          : liste de positions des portes
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Le fichier de niveau est introuvable : {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            lines = [line.rstrip("\r\n") for line in f if line.strip() != ""]

        if not lines:
            raise ValueError(f"Le fichier {filepath} est vide.")

        width = len(lines[0])
        for idx, line in enumerate(lines):
            if len(line) != width:
                raise ValueError(
                    f"Grille irrégulière à la ligne {idx} : longueur {len(line)} attendue {width}."
                )

        grid: List[List[str]] = [list(line) for line in lines]
        player_spawn: Tuple[int, int] = None
        enemies: List[Tuple[str, Tuple[int, int]]] = []
        exit_pos: Tuple[int, int] = None
        keys: List[Tuple[int, int]] = []
        doors: List[Tuple[int, int]] = []

        for r in range(len(grid)):
            for c in range(width):
                char = grid[r][c]
                pos = (r, c)

                if char == "P":
                    player_spawn = pos
                    grid[r][c] = "."  # Case praticable une fois le joueur spawné
                elif char in ("H", "A", "R", "E"):
                    enemy_type = "Hunter" if char == "H" else \
                                 "Ambusher" if char == "A" else \
                                 "RandomEnemy" if char == "R" else "Enemy"
                    enemies.append((enemy_type, pos))
                    grid[r][c] = "."
                elif char == "X":
                    exit_pos = pos
                elif char == "K":
                    keys.append(pos)
                elif char == "D":
                    doors.append(pos)

        return {
            "maze": Maze(grid),
            "player_spawn": player_spawn,
            "enemies": enemies,
            "exit_pos": exit_pos,
            "keys": keys,
            "doors": doors,
        }