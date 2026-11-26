# =============================================================================
# EXERCICE 4 : TESTS UNITAIRES (Fichier : tests/test_entities.py)
# =============================================================================
# Objectif : Valider vos classes avec le framework de test `pytest`.
# Vous devez écrire les tests pour vérifier le bon comportement de :
# - Entity (encapsulation, mouvement valide, collision contre mur)
# - Player (dégâts, mort, respawn)
# - Enemy (choix de case de RandomEnemy, Hunter qui s'approche, collision)
#
# CONSIGNES DE CODAGE :
# -----------------------------------------------------------------------------
# 1. IMPORTS NÉCESSAIRES :
#    - import pytest
#    - from src.entity import Entity
#    - from src.player import Player
#    - from src.enemy import Hunter, Ambusher, RandomEnemy
#
# -----------------------------------------------------------------------------
# 2. CLASSE D'AIDE MockMaze POUR LES TESTS :
# -----------------------------------------------------------------------------
#    Pour tester vos classes sans dépendre du code de vos camarades, créez
#    une petite classe MockMaze simulant une grille 5x5 :
#      - Grille avec des murs '#' autour et au centre, et des cases vides '.'
#      - Méthode is_walkable(self, pos: tuple[int, int]) -> bool
#      - Méthode get_neighbors(self, pos: tuple[int, int]) -> list[tuple[int, int]]
#
# -----------------------------------------------------------------------------
# 3. TESTS UNITAIRES À IMPLÉMENTER :
# -----------------------------------------------------------------------------
#
# Test 1 : def test_entity_initialization():
#   - Instancier Entity(1, 2)
#   - Vérifier avec `assert` :
#       assert entity.row == 1
#       assert entity.col == 2
#       assert entity.position == (1, 2)
#       assert entity.direction == (0, 0)
#
# Test 2 : def test_entity_move_valid():
#   - Créer une entité en (1, 1) et un MockMaze.
#   - Déplacer vers la droite : moved = entity.move((0, 1), maze)
#   - Vérifier :
#       assert moved is True
#       assert entity.position == (1, 2)
#       assert entity.direction == (0, 1)
#
# Test 3 : def test_entity_move_into_wall():
#   - Créer une entité en (1, 1) et un MockMaze.
#   - Tenter d'aller vers le haut dans un mur : moved = entity.move((-1, 0), maze)
#   - Vérifier :
#       assert moved is False
#       assert entity.position == (1, 1)
#
# Test 4 : def test_player_health_and_damage():
#   - Instancier Player(1, 1, initial_lives=3)
#   - Vérifier que player.lives == 3 et player.is_alive is True
#   - Infliger 1 dégât : player.take_damage(1)
#   - Vérifier que player.lives == 2
#   - Infliger 2 dégâts : alive = player.take_damage(2)
#   - Vérifier que player.lives == 0 et alive is False
#
# Test 5 : def test_player_respawn():
#   - Instancier Player(1, 1)
#   - Modifier sa position : player.set_position(3, 3)
#   - Appeler player.respawn()
#   - Vérifier que player.position == (1, 1)
#
# Test 6 : def test_random_enemy_chooses_walkable_neighbor():
#   - Créer un MockMaze, un joueur et un RandomEnemy en (1, 1)
#   - Appeler next_pos = enemy.choose_move(maze, player)
#   - Vérifier que maze.is_walkable(next_pos) is True
#   - Vérifier que next_pos fait partie des voisins de (1, 1)
#
# Test 7 : def test_hunter_approaches_player():
#   - Créer MockMaze, Player en (1, 1) et Hunter en (3, 1)
#   - Calculer la distance de Manhattan initiale (ex: 2 cases)
#   - Exécuter un tour : hunter.update(maze, player)
#   - Vérifier que la nouvelle position du chasseur le rapproche du joueur
#
# Test 8 : def test_collision_detection():
#   - Créer un joueur et un ennemi sur la même case (1, 1)
#   - Vérifier la condition : assert player.position == enemy.position
#
# -----------------------------------------------------------------------------
# 4. LANCEMENT DES TESTS :
#    Exécutez dans votre terminal :
#      pytest tests/test_entities.py
# =============================================================================
