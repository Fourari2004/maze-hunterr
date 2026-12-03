# =============================================================================
# EXERCICE 1 : CLASSE DE BASE "Entity" (Fichier : src/entity.py)
# =============================================================================
# Objectif : Créer la classe de base pour toutes les entités du labyrinthe.
# Ce fichier doit mettre en pratique l'ENCAPSULATION :
# - Attributs protégés (commençant par un underscore : _row, _col, _direction)
# - Accesseurs via le décorateur @property (getters)
#
# CONSIGNES DE CODAGE :
# -----------------------------------------------------------------------------
# 1. IMPORTS :
#    - Importer les types utiles depuis le module `typing` si besoin :
#      ex: Tuple, Optional, Any

from typing import Any, Tuple

# 2. DÉFINITION DE LA CLASSE :
#    - Déclarer la classe `Entity`.

class Entity:

# 3. MÉTHODE __init__(self, row: int, col: int) :
#    - Initialiser la coordonnée de ligne protégée : self._row = row
#    - Initialiser la coordonnée de colonne protégée : self._col = col
#    - Initialiser la direction protégée : self._direction = (0, 0)

    def __init__(self, row, col):
        self._row = row
        self._col = col
        self._direction = (0,0)

