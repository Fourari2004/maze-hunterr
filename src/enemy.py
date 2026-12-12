# =============================================================================
# EXERCICE 3 : CLASSES DES ENNEMIS & IA (Fichier : src/enemy.py)
# =============================================================================
# Objectif : Mettre en œuvre le POLYMORPHISME et l'ABSTRACTION.
# - Une classe mère abstraite `Enemy` héritant de `Entity` et de `ABC`.
# - 3 sous-classes concrètes redéfinissant chacune `choose_move()` :
#     1. `Hunter` (Poursuivant) : cherche le chemin le plus court vers le joueur.
#     2. `Ambusher` (Embusqué) : anticipe la trajectoire du joueur.
#     3. `RandomEnemy` (Aléatoire) : patrouille en choisissant une case au hasard.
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
from src.entity import Entity
from src.player import Player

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
    def choose_move(self, maze, player):
        pass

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
        neighbors = maze.get_neighbors(self.position)
        if not neighbors:
            return None

        return min(
            neighbors,
            key=lambda pos: abs(pos[0] - player.row) + abs(pos[1] - player.col)
        )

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
        neighbors = maze.get_neighbors(self.position)
        if not neighbors:
            return None

        target_row = player.row + player.direction[0] * self.lookahead
        target_col = player.col + player.direction[1] * self.lookahead
        target = (target_row, target_col)

        if not maze.is_walkable(target):
            target = player.position

        return min(
            neighbors,
            key=lambda pos: abs(pos[0] - target[0]) + abs(pos[1] - target[1])
        )

# -----------------------------------------------------------------------------
# 5. SOUS-CLASSE 3 : RandomEnemy(Enemy) — LE RÔDEUR ALÉATOIRE
# -----------------------------------------------------------------------------
#    - Méthode __init__(self, row: int, col: int) :
#        * Appeler super().__init__(row, col, name="RandomEnemy")
#
#    - Méthode choose_move(self, maze, player) :
#        * Récupérer les cases voisines libres : neighbors = maze.get_neighbors(self.position)
#        * Si neighbors n'est pas vide :
#            - Choisir une case au hasard : random.choice(neighbors)
#            - Retourner cette case
#        * Si aucun voisin n'est libre, retourner None.

class RandomEnemy(Enemy):

    def __init__(self, row, col):
        super().__init__(row, col, name="RandomEnemy")

    def choose_move(self, maze, player):
        neighbors = maze.get_neighbors(self.position)
        if not neighbors:
            return None

        return random.choice(neighbors)
# =============================================================================