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

