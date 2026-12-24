# Moteur principal du jeu Maze Hunter

from enemy import Ambusher, Hunter, RandomEnemy
from level_manager import LevelManager
from maze_loader import MazeLoader
from player import Player
from score_manager import ScoreManager


class Game:
    # Classe qui coordonne le labyrinthe, le joueur, les ennemis, les niveaux et le score

    def __init__(self, level_files=None):
        # Initialise les gestionnaires et les etats du jeu
        self._level_manager = LevelManager(level_files)
        self._score_manager = ScoreManager()
        self._maze = None
        self._player = None
        self._enemies = []
        self._level_enemy_spawns = []
        self._enemy_count_override = None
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
    def score_manager(self):
        # Expose le gestionnaire pour les actions de jeu qui attribuent des points
        return self._score_manager

    @property
    def keys_remaining(self):
        # Retourne les positions des cles restant a ramasser
        return tuple(self._keys)

    @property
    def level_number(self):
        # Retourne le numero du niveau actuel
        return self._level_manager.current_level_number

    @property
    def exit_pos(self):
        # Retourne la position de la sortie du niveau courant
        return self._exit_pos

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

        self._level_enemy_spawns = data["enemies"]
        self._enemies = self._build_enemies(
            self._level_enemy_spawns,
            self._enemy_count_override,
        )

    def set_enemy_count(self, count):
        if isinstance(count, bool) or not isinstance(count, int) or count < 1:
            raise ValueError("Le nombre d'ennemis doit etre un entier positif.")

        enemies = None
        if self._maze is not None:
            enemies = self._build_enemies(self._level_enemy_spawns, count)

        self._enemy_count_override = count
        if enemies is not None:
            self._enemies = enemies

    def _build_enemies(self, spawns, count=None):
        target_count = len(spawns) if count is None else count
        selected_spawns = list(spawns[:target_count])

        if target_count > len(selected_spawns):
            occupied = {
                self._player.position,
                self._exit_pos,
                *self._keys,
                *self._doors,
                *(pos for _, pos in selected_spawns),
            }
            candidates = [
                (row, col)
                for row in range(self._maze.height)
                for col in range(self._maze.width)
                if self._maze.get_cell((row, col)) == "."
                and (row, col) not in occupied
            ]
            player_row, player_col = self._player.position
            candidates.sort(
                key=lambda pos: (
                    abs(pos[0] - player_row) + abs(pos[1] - player_col),
                    pos,
                ),
                reverse=True,
            )
            extra_count = target_count - len(selected_spawns)
            if len(candidates) < extra_count:
                raise ValueError("Le niveau ne contient pas assez de cases libres.")

            enemy_types = [enemy_type for enemy_type, _ in spawns] or ["Hunter"]
            for index in range(extra_count):
                enemy_type = enemy_types[index % len(enemy_types)]
                selected_spawns.append((enemy_type, candidates[index]))

        enemies = []
        for enemy_type, pos in selected_spawns:
            if enemy_type == "Hunter":
                enemies.append(Hunter(pos[0], pos[1]))
            elif enemy_type == "Ambusher":
                enemies.append(Ambusher(pos[0], pos[1]))
            elif enemy_type == "RandomEnemy":
                enemies.append(RandomEnemy(pos[0], pos[1]))
        return enemies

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
        if self._player.position == self._exit_pos and not self._keys:
            self._score_manager.add_points(100)
            if self._level_manager.has_next_level():
                self._level_manager.next_level()
                self.load_level()
            else:
                self._victory = True
            return True

        return moved

    def update_enemies(self):
        # Fait poursuivre le joueur par les ennemis, independamment de ses pas
        if self._game_over or self._victory:
            return False

        for enemy in self._enemies:
            enemy.update(self._maze, self._player)

        self._check_collisions()
        return True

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

    def advance_level(self):
        # Passe au niveau suivant ou recommence au premier apres le dernier
        if not self._level_manager.next_level():
            self._level_manager.reset()
        self._game_over = False
        self._victory = False
        self.load_level()
