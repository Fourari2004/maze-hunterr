# =============================================================================
# EXERCICE 2 : CLASSE DU JOUEUR "Player" (Fichier : src/player.py)
# =============================================================================
# Objectif : Créer la classe Player en appliquant le principe d'HÉRITAGE.
# Player doit hériter de la classe Entity et ajouter la gestion des vies,
# des dégâts et des commandes de jeu.
#
# CONSIGNES DE CODAGE :
# -----------------------------------------------------------------------------
# 1. IMPORTS :
#    - Importer `Entity` depuis `src.entity`
#    - Importer les types utiles (`Tuple`, `Any`, `Optional`) depuis `typing`
#
# 2. DÉFINITION DE LA CLASSE :
#    - Déclarer la classe `Player` qui hérite de `Entity` :
#        class Player(Entity):
#
# 3. CONSTANTE DE CLASSE (DIRECTIONS) :
#    - Définir un dictionnaire DIRECTIONS qui associe le nom de la touche/action
#      au tuple de déplacement correspondant :
#        "UP": (-1, 0)
#        "DOWN": (1, 0)
#        "LEFT": (0, -1)
#        "RIGHT": (0, 1)
#
# 4. MÉTHODE __init__(self, row: int, col: int, initial_lives: int = 3) :
#    - Appeler le constructeur de la classe mère : super().__init__(row, col)
#    - Initialiser l'attribut protégé du nombre de vies : self._lives = initial_lives
#    - Sauvegarder la position de spawn de départ : self._spawn_pos = (row, col)
#    - (Optionnel) Initialiser l'inventaire ou le compteur de clés : self._keys = 0
#
# 5. GETTERS AVEC @property :
#    - Définir @property def lives(self) -> int:
#        -> Retourne le nombre de vies actuel (self._lives)
#    - Définir @property def is_alive(self) -> bool:
#        -> Retourne True si self._lives > 0, sinon False
#    - Définir @property def spawn_pos(self) -> Tuple[int, int]:
#        -> Retourne le tuple de la position initiale de réapparition
#
# 6. MÉTHODE take_damage(self, amount: int = 1) -> bool :
#    - Réduire le nombre de vies : self._lives = max(0, self._lives - amount)
#    - Retourner self.is_alive (True s'il survit, False si mort / Game Over)
#
# 7. MÉTHODE respawn(self) -> None :
#    - Replacer le joueur à son point de spawn d'origine :
#        self.set_position(self._spawn_pos[0], self._spawn_pos[1])
#
# 8. MÉTHODE move_by_name(self, direction_name: str, maze: Any) -> bool :
#    - Convertir le nom de direction en majuscules (ex: direction_name.upper())
#    - Vérifier si ce nom existe dans self.DIRECTIONS
#    - Si oui :
#        - Récupérer le tuple de déplacement correspondant
#        - Appeler self.move(direction_tuple, maze) et renvoyer son résultat
#    - Si non :
#        - Retourner False
# =============================================================================
