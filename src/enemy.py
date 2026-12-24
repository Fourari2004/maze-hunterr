# =============================================================================
# EXERCICE 3 : CLASSES DES ENNEMIS & IA (Fichier : src/enemy.py)
# =============================================================================
# Objectif : Mettre en œuvre le POLYMORPHISME et l'ABSTRACTION.
# - Une classe mère abstraite `Enemy` héritant de `Entity` et de `ABC`.
# - 3 sous-classes concrètes redéfinissant chacune `choose_move()` :
#     1. `Hunter` (Poursuivant) : cherche le chemin le plus court vers le joueur.
#     2. `Ambusher` (Embusqué) : anticipe la trajectoire du joueur.
#     3. `RandomEnemy` : poursuit le joueur en variant aleatoirement les chemins égaux.
#
# CONSIGNES DE CODAGE :
# -----------------------------------------------------------------------------
# 1. IMPORTS NÉCESSAIRES :
#    - import random
#    - from abc import ABC, abstractmethod
#    - from src.entity import Entity
#    - from src.player import Player

import random
from abc import ABC, abstractmethod
from entity import Entity
from pathfinding import PathFinder
from player import Player

# -----------------------------------------------------------------------------
# 2. CLASSE ABSTRAITE Enemy(Entity, ABC) :
# -----------------------------------------------------------------------------
#    - Méthode __init__(self, row: int, col: int, name: str = "Enemy") :
#        * Appeler le constructeur parent : super().__init__(row, col)
#        * Enregistrer le nom : self.name = name
#        * Enregistrer le point de départ : self.spawn_pos = (row, col)
#
#    - Méthode abstraite avec le décorateur @abstractmethod :
#        def choose_move(self, maze, player):
#        * Doit être annotée avec @abstractmethod et contenir `pass`.
#        * Elle devra retourner les coordonnées (next_row, next_col) de la prochaine
#          case choisie par l'ennemi, ou None si aucune case n'est disponible.

class Enemy(Entity, ABC):

    def __init__(self, row, col, name="Enemy"):
        super().__init__(row, col)
        self.name = name
        self.spawn_pos = (row, col)

    @abstractmethod

    def _next_step_toward(self, maze, target):
        path = PathFinder.bfs(maze, self.position, target)
        return path[1] if len(path) > 1 else None

#    - Méthode update(self, maze, player):
#        * Appeler self.choose_move(maze, player) pour déterminer la case cible.
#        * Si aucune case n'est retournée (None), renvoyer False.
#        * Sinon, calculer la direction relative :
#            d_row = target[0] - self.row
#            d_col = target[1] - self.col
#        * Appeler self.move((d_row, d_col), maze) et retourner son résultat.

    def update(self, maze, player):
        target = self.choose_move(maze, player)
        if target is None:
            return False

        d_row = target[0] - self.row
        d_col = target[1] - self.col
        return self.move((d_row, d_col), maze)

# -----------------------------------------------------------------------------
# 3. SOUS-CLASSE 1 : Hunter(Enemy) — LE CHASSEUR
# -----------------------------------------------------------------------------
#    - Méthode __init__(self, row: int, col: int) :
#        * Appeler super().__init__(row, col, name="Hunter")
#
#    - Méthode choose_move(self, maze, player) :
#        * Récupérer les cases voisines libres : neighbors = maze.get_neighbors(self.position)
#        * Si aucune case voisine n'est disponible, retourner None.
#        * Sinon, trouver parmi ces voisins celui qui a la distance de Manhattan
#          la plus petite vers le joueur :
#            distance = abs(voisin[0] - player.row) + abs(voisin[1] - player.col)
#        * Astuce : vous pouvez utiliser min(neighbors, key=lambda pos: abs(pos[0]-player.row) + abs(pos[1]-player.col))
#        * Retourner la meilleure case (row, col).

class Hunter(Enemy):

    def __init__(self, row, col):
        super().__init__(row, col, name="Hunter")

    def choose_move(self, maze, player):
        return self._next_step_toward(maze, player.position)

# -----------------------------------------------------------------------------
# 4. SOUS-CLASSE 2 : Ambusher(Enemy) — L'EMBUSQUÉ
# -----------------------------------------------------------------------------
#    - Méthode __init__(self, row: int, col: int, lookahead: int = 2) :
#        * Appeler super().__init__(row, col, name="Ambusher")
#        * Enregistrer le pas d'anticipation : self.lookahead = lookahead
#
#    - Méthode choose_move(self, maze, player) :
#        * Récupérer les cases voisines libres : neighbors = maze.get_neighbors(self.position)
#        * Si neighbors est vide, retourner None.
#        * Calculer la position prédite du joueur :
#            target_row = player.row + player.direction[0] * self.lookahead
#            target_col = player.col + player.direction[1] * self.lookahead
#        * Si la case cible n'est pas praticable selon maze.is_walkable((target_row, target_col)),
#          se rabattre sur la position directe du joueur : (player.row, player.col)
#        * Choisir parmi neighbors la case qui minimise la distance de Manhattan vers cette cible.
#        * Retourner cette case (row, col).

class Ambusher(Enemy):

    def __init__(self, row, col, lookahead=2):
        super().__init__(row, col, name="Ambusher")
        self.lookahead = lookahead

    def choose_move(self, maze, player):
        target_row = player.row + player.direction[0] * self.lookahead
        target_col = player.col + player.direction[1] * self.lookahead
        target = (target_row, target_col)

        if not maze.is_walkable(target):
            target = player.position

        next_step = self._next_step_toward(maze, target)
        if next_step is None and target != player.position:
            return self._next_step_toward(maze, player.position)
        return next_step

# -----------------------------------------------------------------------------
# 5. SOUS-CLASSE 3 : RandomEnemy(Enemy) — LE POURSUITEUR IMPRÉVISIBLE
# -----------------------------------------------------------------------------
#    - Méthode __init__(self, row: int, col: int) :
#        * Appeler super().__init__(row, col, name="RandomEnemy")
#
#    - Méthode choose_move(self, maze, player) :
#        * Choisir au hasard parmi les voisins qui restent sur un chemin le plus court
#          vers le joueur.

class RandomEnemy(Enemy):

    def __init__(self, row, col):
        super().__init__(row, col, name="RandomEnemy")

    def choose_move(self, maze, player):
        neighbors = maze.get_neighbors(self.position)
        if not neighbors:
            return None

        paths = {
            neighbor: PathFinder.bfs(maze, neighbor, player.position)
            for neighbor in neighbors
        }
        reachable = {
            neighbor: path
            for neighbor, path in paths.items()
            if path
        }
        if not reachable:
            return None

        shortest_length = min(len(path) for path in reachable.values())
        best_moves = [
            neighbor
            for neighbor, path in reachable.items()
            if len(path) == shortest_length
        ]
        return random.choice(best_moves)
# =============================================================================