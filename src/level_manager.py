# Gestionnaire de niveaux pour le jeu Maze Hunter


class LevelManager:
    # Classe qui gere la progression entre les niveaux

    def __init__(self, level_files=None):
        # Liste des fichiers de niveaux et index du niveau actuel
        if level_files is None:
            level_files = ["levels/level1.txt", "levels/level2.txt"]
        self._levels = list(level_files)
        self._current_index = 0

    @property
    def current_level_number(self):
        # Retourne le numero du niveau actuel (commence a 1)
        if not self._levels:
            return 0
        return self._current_index + 1

    @property
    def total_levels(self):
        # Retourne le nombre total de niveaux
        return len(self._levels)

    @property
    def current_level_path(self):
        # Retourne le chemin du fichier du niveau actuel
        if self._current_index < len(self._levels):
            return self._levels[self._current_index]
        return None

    def has_next_level(self):
        # Verifie s'il existe un niveau suivant
        return self._current_index + 1 < len(self._levels)

    def next_level(self):
        # Passe au niveau suivant si disponible
        if self.has_next_level():
            self._current_index += 1
            return True
        return False

    def reset(self):
        # Revient au premier niveau
        self._current_index = 0
