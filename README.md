# 🎮 Maze Hunter — Le Labyrinthe des Monstres Intelligents

> **Mini-Projet POO Python (Niveau Avancé ★★★ — Projet n° 47 : Labyrinthe avec poursuivants)**  
> Réalisé en groupe de 3 étudiants.

---

## 📖 Sommaire
1. [Présentation du Projet](#-présentation-du-projet)
2. [Piliers de la Programmation Orientée Objet (POO)](#-piliers-de-la-programmation-orientée-objet-poo)
3. [Comportement des Ennemis & Algorithmes d'IA](#-comportement-des-ennemis--algorithmes-dia)
4. [Répartition du Travail & Rôles](#-répartition-du-travail--rôles)
5. [Structure du Projet](#-structure-du-projet)
6. [Spécifications Techniques & Conventions](#-spécifications-techniques--conventions)
7. [Installation & Démarrage](#-installation--démarrage)
8. [Workflow Git & Collaboration](#-workflow-git--collaboration)
9. [Feuille de Route (Roadmap)](#-feuille-de-route-roadmap)

---

## 🎯 Présentation du Projet

**Maze Hunter** est un jeu inspiré des classiques de l'arcade (comme *Pac-Man*) combinant exploration de donjons/labyrinthes, survie, collecte d'items et poursuivants dotés d'intelligences artificielles autonomes.

### Objectifs du Jeu :
- **Explorer** un dédale de couloirs généré ou chargé depuis des fichiers de niveaux.
- **Collecter** des bonus, trésors et clés tout en évitant les pièges.
- **Échapper** à des monstres intelligents aux comportements variés.
- **Survivre** avec un système de 3 vies, atteindre la sortie et progresser à travers des niveaux de difficulté croissante.

### Philosophie de Conception :
Le projet est conçu avec une **séparation stricte entre le Modèle (logique métier) et la Vue (interface graphique)** :
- **Phase 1 (Logique pure)** : Implémentation manuelle et complète de la logique métier (déplacements, collisions, algorithmes de pathfinding, gestion des tours) testable intégralement sans GUI via `pytest` et jouable en terminal.
- **Phase 2 (Interface graphique)** : Couche de rendu Pygame connectée aux classes métier existantes sans altérer leur logique interne.

---

## 🏛️ Piliers de la Programmation Orientée Objet (POO)

Le projet met en œuvre de manière concrète et rigoureuse les 4 grands concepts de la POO :

| Concept POO | Application concrète dans Maze Hunter |
| :--- | :--- |
| **Encapsulation** | Les états internes (`_grid`, `_health`, `_score`, coordonnées) sont protégés. L'accès et la mutation se font via des propriétés `@property` et des méthodes dédiées (`is_walkable()`, `take_damage()`). |
| **Héritage** | Une classe de base `Entity` factorise la position et les mécaniques de déplacement pour le joueur (`Player`) et les monstres (`Enemy`). |
| **Polymorphisme** | Chaque type d'ennemi redéfinit sa propre méthode de décision `choose_move()` : le jeu manipule une collection d'ennemis de façon uniforme sans se soucier de leur sous-type concret. |
| **Abstraction / Découplage** | Les algorithmes de recherche de chemin (`PathFinder`) et de chargement (`MazeLoader`) sont indépendants des règles de jeu (`Game`). |

---

## 👾 Comportement des Ennemis & Algorithmes d'IA

Les ennemis exploitent différentes stratégies algorithmiques pour traquer ou déstabiliser le joueur :

1. **Le Chasseur (*Hunter*) — Recherche du plus court chemin** :
   - Calcule à chaque tour le chemin optimal vers la position actuelle du joueur.
   - Utilise **BFS (Breadth-First Search)** pour les graphes non pondérés ou **A\*** avec distance de Manhattan comme heuristique.
2. **L'Embusqué (*Ambusher*) — Anticipation de trajectoire** :
   - Prédit la prochaine position du joueur en fonction de sa direction de déplacement et cherche à lui couper la route.
3. **Le Rôdeur (*RandomEnemy*) — Patrouille aléatoire** :
   - Effectue des déplacements pseudo-aléatoires ou suit un circuit de ronde, créant de l'imprévisibilité.

---

## 👥 Répartition du Travail & Rôles

Le développement est partagé de manière équilibrée et modulaire entre les trois membres de l'équipe :

```
                  ┌──────────────────────────────────────────────┐
                  │                 Étudiant 3                   │
                  │        Moteur de Jeu & Progression           │
                  │   (game.py, level_manager, score_manager)    │
                  └──────────────┬────────────────┬──────────────┘
                                 │                │
            Utilise le labyrinthe│                │Utilise les entités
                                 ▼                ▼
┌───────────────────────────────────────┐  ┌───────────────────────────────────────┐
│              Étudiant 1               │  │              Étudiant 2               │
│        Labyrinthe & Algorithmes       │  │           Joueur & Ennemis            │
│ (maze.py, maze_loader, pathfinding)   │  │   (entity.py, player.py, enemy.py)    │
└───────────────────────────────────────┘  └───────────────────────────────────────┘
```

### Étudiant 1 — Labyrinthe & Algorithmes (`feature/maze-pathfinding`)
- Représentation matricielle du labyrinthe ([`src/maze.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/maze.py)).
- Parsing et validation des fichiers de niveaux ([`src/maze_loader.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/maze_loader.py)).
- Algorithmes de recherche de chemin BFS et A\* ([`src/pathfinding.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/pathfinding.py)).
- Tests unitaires associés ([`tests/test_maze.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/tests/test_maze.py), [`tests/test_pathfinding.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/tests/test_pathfinding.py)).

### Étudiant 2 — Joueur & Ennemis (`feature/entities-enemies`)
- Classe mère commune ([`src/entity.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/entity.py)).
- Gestion du joueur, des déplacements légaux et des points de vie ([`src/player.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/player.py)).
- Classe de base et spécialisations des ennemis `Hunter`, `Ambusher`, `RandomEnemy` ([`src/enemy.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/enemy.py)).
- Tests unitaires associés ([`tests/test_entities.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/tests/test_entities.py)).

### Étudiant 3 — Moteur de Jeu & Intégration (`feature/game-manager`)
- Orchestration de la boucle de jeu et des tours de jeu ([`src/game.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/game.py)).
- Gestion de la progression et des transitions de niveaux ([`src/level_manager.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/level_manager.py)).
- Calcul, historique et persistance des scores ([`src/score_manager.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/src/score_manager.py)).
- Tests d'intégration et scénarios complets ([`tests/test_game.py`](file:///c:/Users/foura/Desktop/Maze-Hunter/tests/test_game.py)).

---

## 📁 Structure du Projet

```text
maze-hunter-poo/
├── README.md              # Documentation complète du projet
├── .gitignore             # Fichiers et dossiers exclus du versionnement
├── requirements.txt       # Dépendances Python (ex: pytest, pygame)
├── main.py                # Point d'entrée de l'application
│
├── src/                   # Code source principal (Logique métier POO)
│   ├── maze.py            # Classe Maze (grille, murs, accessibilité)
│   ├── maze_loader.py     # Chargement des fichiers de labyrinthe
│   ├── pathfinding.py     # Algorithmes de recherche de chemin (BFS, A*)
│   ├── entity.py          # Classe abstraite / de base Entity
│   ├── player.py          # Classe Player (joueur, inventaire, vies)
│   ├── enemy.py           # Classes Enemy, Hunter, Ambusher, RandomEnemy
│   ├── game.py            # Moteur central et boucle de jeu
│   ├── level_manager.py   # Gestionnaire de niveaux et progression
│   └── score_manager.py   # Gestionnaire de score et persistance
│
├── levels/                # Fichiers texte définissant les labyrinthes
│   ├── level1.txt         # Niveau 1 (démarrage)
│   └── level2.txt         # Niveau 2 (avancé)
│
└── tests/                 # Suite de tests automatisés (pytest)
    ├── test_maze.py       # Tests de la grille et des collisions de murs
    ├── test_pathfinding.py# Tests des algorithmes BFS et A*
    ├── test_entities.py   # Tests du joueur et des monstres
    └── test_game.py       # Tests d'intégration et des règles de jeu
```

---

## 📐 Spécifications Techniques & Conventions

Pour garantir l'interopérabilité entre les modules développés par chaque membre, les conventions suivantes sont adoptées :

### 1. Système de Coordonnées
- Les coordonnées sont **toujours** représentées sous forme de tuples Python : `(ligne, colonne)` (indices basés sur 0).
- Exemple : `(0, 0)` correspond au coin supérieur gauche.
- Les déplacements élémentaires :
  - Haut : `(-1, 0)`
  - Bas : `(+1, 0)`
  - Gauche : `(0, -1)`
  - Droite : `(0, +1)`

### 2. Format des Fichiers de Niveaux (`levels/*.txt`)
Les niveaux sont des fichiers texte rectangulaires :
- `#` : Mur infranchissable
- `.` : Case vide / praticable
- `P` : Position initiale du joueur
- `E` / `H` / `A` / `R` : Positions initiales des ennemis
- `K` : Clé
- `D` : Porte fermée
- `X` : Sortie du labyrinthe

### 3. Contrats d'Interface Clés

| Classe | Méthode clé | Rôle attendu |
| :--- | :--- | :--- |
| `Maze` | `is_walkable(pos: tuple[int, int]) -> bool` | Vérifie si la case est dans la grille et n'est pas un mur. |
| `Maze` | `get_neighbors(pos: tuple[int, int]) -> list[tuple[int, int]]` | Renvoie la liste des cases libres adjacentes. |
| `PathFinder` | `bfs(maze, start, goal) -> list[tuple[int, int]]` | Renvoie le chemin le plus court calculé par BFS. |
| `PathFinder` | `astar(maze, start, goal) -> list[tuple[int, int]]` | Renvoie le chemin optimal calculé par A\*. |
| `Entity` | `move(direction: tuple[int, int], maze: Maze) -> bool` | Déplace l'entité si la case cible est accessible. |
| `Enemy` | `choose_move(maze: Maze, player: Player) -> tuple[int, int]` | Retourne la prochaine coordonnée choisie par l'IA. |
| `Game` | `update()` / `step(action)` | Exécute un tour de jeu (déplacement, mise à jour IA, collisions). |

---

## 🚀 Installation & Démarrage

### Prérequis
- **Python 3.10+**
- **Git**

### 1. Cloner le Dépôt
```bash
git clone https://github.com/Fourari2004/Maze-Hunter.git
cd Maze-Hunter
```

### 2. Créer et Activer l'Environnement Virtuel
- **Sous Windows (PowerShell) :**
  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```
- **Sous macOS / Linux :**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 3. Installer les Dépendances
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Exécuter les Tests Unitaires
```bash
python -m pytest
```

### Afficher l'écran-titre Pygame
```bash
python -m src.title_screen
```
L'écran reprend l'illustration de `assets/screens/title_screen.jpg`. Appuyez sur
Entrée ou Espace pour signaler le démarrage, sur Échap pour fermer, ou utilisez
la croix de la fenêtre. La partie jouable reste accessible avec `python main.py`.

---

## 🌿 Workflow Git & Collaboration

Pour éviter les conflits et assurer une intégration propre du code :

1. **Règle d'or** : Ne jamais pousser directement sur la branche `main`.
2. **Créer sa branche de fonctionnalité** :
   ```bash
   git switch -c feature/nom-de-votre-fonctionnalite
   ```
3. **Enregistrer ses commits régulièrement** :
   ```bash
   git add .
   git commit -m "feat(maze): add is_walkable and get_neighbors methods"
   ```
4. **Pousser sa branche et ouvrir une Pull Request** :
   ```bash
   git push -u origin feature/nom-de-votre-fonctionnalite
   ```
5. **Revue de code & Fusion** : La Pull Request est validée par au moins un autre membre de l'équipe avant d'être fusionnée dans `main`.

---

## 🗓️ Feuille de Route (Roadmap)

- [x] **Sprint 1 — Initialisation & Conception**
  - [x] Création du dépôt et de l'arborescence
  - [x] Rédaction du cahier des charges et documentation technique (`README.md`)
  - [x] Définition des conventions et signatures des méthodes
- [ ] **Sprint 2 — Cœur Métier & Algorithmes (Sans GUI)**
  - [ ] Implémentation de `Maze` et `MazeLoader`
  - [ ] Implémentation des algorithmes BFS et A\* dans `PathFinder`
  - [ ] Implémentation de la hiérarchie `Entity`, `Player` et `Enemy`
  - [ ] Validation complète par les tests unitaires (`pytest`)
- [ ] **Sprint 3 — Moteur de Jeu & Intégration Terminal**
  - [ ] Implémentation de `Game`, `LevelManager` et `ScoreManager`
  - [ ] Première version jouable dans le terminal
- [ ] **Sprint 4 — Interface Graphique & Finitions**
  - [ ] Intégration de l'interface Pygame (sprites, animations, interface utilisateur)
  - [ ] Écran titre, menu pause, gestion des victoires / défaites
  - [ ] Préparation du support de soutenance et démonstration
