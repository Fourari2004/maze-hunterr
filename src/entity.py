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

# 4. GETTERS AVEC @property (ENCAPSULATION) :
#    - Définir @property def position(self) -> Tuple[int, int]:
#        -> Doit retourner le tuple (self._row, self._col)
#    - Définir @property def row(self) -> int:
#        -> Doit retourner la ligne self._row
#    - Définir @property def col(self) -> int:
#        -> Doit retourner la colonne self._col
#    - Définir @property def direction(self) -> Tuple[int, int]:
#        -> Doit retourner la direction actuelle self._direction

    @property
    def position(self):
        return self._row, self._col

    @property
    def row(self):
        return self._row

    @property
    def col(self):
        return self._col

    @property
    def direction(self):
        return self._direction
    
# 5. MÉTHODE can_move(self, direction: Tuple[int, int], maze: Any) -> bool :
#    - Calculer la coordonnée de destination :
#        new_row = self._row + direction[0]
#        new_col = self._col + direction[1]
#    - Demander au labyrinthe si la case est praticable :
#        maze.is_walkable((new_row, new_col))
#    - Retourner True si la case est accessible, False sinon.

    def can_move(self, direction, maze):
        new_row = self._row + direction[0]
        new_col = self._col + direction[1]

        return maze.is_walkable((new_row, new_col))

# 6. MÉTHODE move(self, direction: Tuple[int, int], maze: Any) -> bool :
#    - Enregistrer la nouvelle direction dans self._direction = direction
#    - Vérifier si le mouvement est possible (utiliser self.can_move)
#    - Si oui :
#        - Mettre à jour self._row et self._col avec les nouvelles coordonnées
#        - Retourner True
#    - Si non :
#        - Ne pas modifier les coordonnées
#        - Retourner False

    def move(self, direction, maze):
        self._direction = direction

        if self.can_move(direction, maze):
            new_row = self._row + direction[0]
            new_col = self._col + direction[1]
            self._row = new_row
            self._col = new_col
            return True

        return False


# 7. MÉTHODE set_position(self, row: int, col: int) -> None :
#    - Mettre à jour directement self._row = row et self._col = col
#    - Remettre éventuellement self._direction à (0, 0)

    def set_position(self, row, col):
        self._row = row
        self._col = col
        self._direction = (0,0)

