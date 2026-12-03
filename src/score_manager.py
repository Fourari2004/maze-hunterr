# Gestionnaire de score pour le jeu Maze Hunter

class ScoreManager:
    # Classe qui gere le score du joueur
    def __init__(self):
        # Au debut le score est a 0
        self._score = 0

    @property
    def score(self):
        # Retourne le score actuel
        return self._score

    def add_points(self, amount):
        # Ajoute des points positifs au score
        if amount < 0:
            raise ValueError("Les points a ajouter doivent etre positifs.")
        self._score += amount
        return self._score

    def lose_points(self, amount):
        # Retire des points sans descendre sous 0
        if amount < 0:
            raise ValueError("Les points a retirer doivent etre positifs.")
        self._score = max(0, self._score - amount)
        return self._score

    def reset(self):
        # Remet le score a 0
        self._score = 0
