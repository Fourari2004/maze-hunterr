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

