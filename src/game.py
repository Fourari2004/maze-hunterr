# Moteur principal du jeu Maze Hunter

from src.enemy import Ambusher, Hunter, RandomEnemy
from src.level_manager import LevelManager
from src.maze_loader import MazeLoader
from src.player import Player
from src.score_manager import ScoreManager


class Game:
    # Classe qui coordonne le labyrinthe, le joueur, les ennemis, les niveaux et le score

    def __init__(self, level_files=None):
        # Initialise les gestionnaires et les etats du jeu
        self._level_manager = LevelManager(level_files)
        self._score_manager = ScoreManager()
        self._maze = None
        self._player = None
        self._enemies = []
        self._exit_pos = None
        self._keys = []
        self._doors = []
        self._game_over = False
        self._victory = False

    @property
    def maze(self):
        # Retourne le labyrinthe actuel
        return self._maze

    @property
    def player(self):
        # Retourne le joueur
        return self._player

    @property
    def enemies(self):
        # Retourne la liste des ennemis
        return self._enemies

    @property
    def score(self):
        # Retourne le score actuel
        return self._score_manager.score

    @property
    def level_number(self):
        # Retourne le numero du niveau actuel
        return self._level_manager.current_level_number

    def is_game_over(self):
        # Retourne True si le joueur a perdu
        return self._game_over

    def is_victory(self):
        # Retourne True si le joueur a gagne tous les niveaux
        return self._victory

    def load_level(self):
        # Charge le niveau courant depuis le fichier avec MazeLoader
        path = self._level_manager.current_level_path
        data = MazeLoader.load_from_file(path)

        self._maze = data["maze"]
        self._exit_pos = data["exit_pos"]
        self._keys = list(data["keys"])
        self._doors = list(data["doors"])

        # Cree le joueur a sa position de depart
        spawn = data["player_spawn"]
        if spawn is None:
            spawn = (1, 1)
        self._player = Player(spawn[0], spawn[1])

        # Cree les ennemis selon leur type
        self._enemies = []
        for enemy_type, pos in data["enemies"]:
            if enemy_type == "Hunter":
                self._enemies.append(Hunter(pos[0], pos[1]))
            elif enemy_type == "Ambusher":
                self._enemies.append(Ambusher(pos[0], pos[1]))
            elif enemy_type == "RandomEnemy":
                self._enemies.append(RandomEnemy(pos[0], pos[1]))

    def step(self, action):
        # Execute un tour de jeu (action = UP, DOWN, LEFT, RIGHT)
        if self._game_over or self._victory:
            return False

        # Deplace le joueur
        moved = self._player.move_by_name(action, self._maze)

        # Verifie si le joueur ramasse une cle
        if self._player.position in self._keys:
            self._keys.remove(self._player.position)
            self._maze.set_cell(self._player.position, ".")
            self._score_manager.add_points(50)

            # Ouvre toutes les portes quand toutes les cles sont ramassees
            if not self._keys:
                for door_pos in self._doors:
                    self._maze.set_cell(door_pos, ".")
                self._doors = []

        # Verifie collision apres le deplacement du joueur
        self._check_collisions()
        if self._game_over:
            return True

        # Verifie si le joueur atteint la sortie
        if self._player.position == self._exit_pos:
            self._score_manager.add_points(100)
            if self._level_manager.has_next_level():
                self._level_manager.next_level()
                self.load_level()
            else:
                self._victory = True
            return True

        # Deplace chaque ennemi
        for enemy in self._enemies:
            enemy.update(self._maze, self._player)

        # Verifie collision apres le deplacement des ennemis
        self._check_collisions()
        return moved

    def _check_collisions(self):
        # Verifie si un ennemi touche le joueur
        for enemy in self._enemies:
            if enemy.position == self._player.position:
                self._score_manager.lose_points(20)
                alive = self._player.take_damage(1)
                if not alive:
                    self._game_over = True
                else:
                    self._player.respawn()
                    for e in self._enemies:
                        e.set_position(e.spawn_pos[0], e.spawn_pos[1])
                break

    def reset(self):
        # Reinitialise toute la partie depuis le debut
        self._score_manager.reset()
        self._level_manager.reset()
        self._game_over = False
        self._victory = False
        self.load_level()
