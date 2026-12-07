import pygame
import pytest
import entities
import enemy
import level
import main
import player


# ==========================================
#  TESTE DE CARREGAMENTO DE IMAGENS (COM FALLBACK)
# ==========================================
def test_load_image_existing_file(monkeypatch):
    #Verifica se a imagem é carregada e redimensionada.
    pygame.init()
    pygame.display.set_mode((1, 1))

    main_image = pygame.Surface((50, 50), pygame.SRCALPHA)

    monkeypatch.setattr(
        "entities.os.path.exists",
        lambda path: True
    )

    monkeypatch.setattr(
        "entities.pygame.image.load",
        lambda path: main_image
    )

    img = entities.load_image("imagem.png", (20, 30), (255, 0, 0))

    assert img.get_size() == (20, 30)


def test_load_image_fallback_rectangle(monkeypatch):
    #Verifica se a superfície substituta é criada.
    monkeypatch.setattr(
        "entities.os.path.exists",
        lambda path: False
    )

    img = entities.load_image(
        "inexistente.png",
        (30, 40),
        (255, 0, 0)
    )

    assert isinstance(img, pygame.Surface)
    assert img.get_size() == (30, 40)


def test_load_image_corrupt_file_warns_and_uses_fallback(monkeypatch):
    monkeypatch.setattr("entities.os.path.exists", lambda path: True)

    def fail_to_load(path):
        raise pygame.error("invalid image data")

    monkeypatch.setattr("entities.pygame.image.load", fail_to_load)

    with pytest.warns(RuntimeWarning, match="imagem-corrompida.png"):
        img = entities.load_image(
            "imagem-corrompida.png",
            (30, 40),
            (255, 0, 0),
        )

    assert isinstance(img, pygame.Surface)
    assert img.get_size() == (30, 40)


# ==========================================
# 4. CLASSES DO JOGO
# ==========================================

# ==========================================
# TESTES DA CLASSE TILE/pisos
# ==========================================
# Testa se o Tile é criado nas coordenadas X e Y informadas.
def test_tile_posicao_inicial():
    image = object()
    tile = entities.Tile(10, 20, image)

    assert tile.x == 10
    assert tile.y == 20


# Testa se o Tile possui largura e altura iguais ao TILE_SIZE.
def test_tile_dimensoes():
    tile = entities.Tile(10, 20, object())

    assert tile.width == 32
    assert tile.height == 32

# ==========================================
# TESTES DA CLASSE BULLET/tiros
# ==========================================
# Testa se a Bullet é criada na posição X e Y informada.
def test_bullet_posicao_inicial():
    bullet = entities.Bullet(50, 100, "right")

    assert bullet.x == 50
    assert bullet.y == 100


# Testa se a Bullet possui largura 12 e altura 6.
def test_bullet_dimensoes():
    bullet = entities.Bullet(50, 100, "right")

    assert bullet.width == 12
    assert bullet.height == 6


# Testa se a velocidade da Bullet é positiva quando direcionada para direita.
def test_bullet_velocidade_direita(monkeypatch):
    monkeypatch.setattr(entities, "BULLET_SPEED", 10)

    bullet = entities.Bullet(50, 100, "right")

    assert bullet.vel_x == 10


# Testa se a velocidade da Bullet é negativa quando direcionada para esquerda.
def test_bullet_velocidade_esquerda(monkeypatch):
    monkeypatch.setattr(entities, "BULLET_SPEED", 10)

    bullet = entities.Bullet(50, 100, "left")

    assert bullet.vel_x == -10  

# ==========================================
# TESTES DO METODO DRAW
# ==========================================

# Testa se o draw utiliza a superfície, a cor do jogador e a Bullet correta.
def test_bullet_draw_utiliza_cor_jogador(monkeypatch):
    bullet = entities.Bullet(50, 100, "right")

    surface = object()
    chamadas = []

    monkeypatch.setattr(entities, "COLOR_BULLET", (255, 0, 0))

    def fake_ellipse(surface_arg, color, rect):
        chamadas.append((surface_arg, color, rect))

    monkeypatch.setattr(pygame.draw, "ellipse", fake_ellipse)

    bullet.draw(surface)

    assert len(chamadas) == 1
    assert chamadas[0][0] is surface
    assert chamadas[0][1] == (255, 0, 0)
    assert chamadas[0][2] is bullet
# ==========================================
# TESTES DA CLASSE ENEMY
# ==========================================

# Testa se o Enemy é criado na posição X e Y informada.
def test_enemy_posicao_inicial():
    enemy_instance = enemy.Enemy(50, 100)

    assert enemy_instance.x == 50
    assert enemy_instance.y == 100


# Testa se o Enemy possui largura e altura de 30 pixels.
def test_enemy_dimensoes():
    enemy_instance = enemy.Enemy(50, 100)

    assert enemy_instance.width == 30
    assert enemy_instance.height == 30

# Testa se os atributos iniciais do Enemy estão corretos.
def test_enemy_atributos_iniciais():
    enemy_instance = enemy.Enemy(50, 100)

    assert enemy_instance.vel_x == -1.5
    assert enemy_instance.vel_y == 0
    assert enemy_instance.direction == "left"
    assert enemy_instance.health == 3
    assert enemy_instance.shoot_cooldown == 90

# Testa se o Enemy para de cair ao colidir com o chão.
def test_enemy_colisao_com_chao(monkeypatch):
    monkeypatch.setattr(enemy, "GRAVITY", 1)

    enemy_instance = enemy.Enemy(10, 1)
    enemy_instance.vel_x = 0

    tile = pygame.Rect(0, 30, 100, 20)

    enemy_instance.update([tile], [])

    assert enemy_instance.bottom == tile.top
    assert enemy_instance.vel_y == 0

# ==========================================
# TESTES DA CLASSE PLAYER
# ==========================================

# Testa se o Player é criado na posição X e Y informada.
def test_player_posicao_inicial():
    player_instance = player.Player(50, 100)

    assert player_instance.x == 50
    assert player_instance.y == 100

# Testa se o Player possui largura 28 e altura 36.
def test_player_dimensoes():
    player_instance = player.Player(50, 100)

    assert player_instance.width == 28
    assert player_instance.height == 36


# Testa se os atributos iniciais do Player estão corretos.
def test_player_atributos_iniciais():
    player_instance = player.Player(50, 100)

    assert player_instance.vel_x == 0
    assert player_instance.vel_y == 0
    assert player_instance.direction == "right"
    assert player_instance.jumping is False
    assert player_instance.max_health == 10
    assert player_instance.health == 10
    assert player_instance.invincible_timer == 0
    assert player_instance.shoot_cooldown == 0
    assert player_instance.bullets == []

# Testa se o Player movimenta para esquerda ao pressionar LEFT.
def test_player_movimenta_esquerda(monkeypatch):
    monkeypatch.setattr(player, "PLAYER_SPEED", 4)

    keys = {
        pygame.K_LEFT: True,
        pygame.K_a: False,
        pygame.K_RIGHT: False,
        pygame.K_d: False,
        pygame.K_UP: False,
        pygame.K_w: False,
        pygame.K_SPACE: False,
        pygame.K_z: False,
        pygame.K_j: False,
        pygame.K_x: False,
    }

    monkeypatch.setattr(
        pygame.key,
        "get_pressed",
        lambda: keys
    )

    player_instance = player.Player(50, 100)
    player_instance.handle_input()

    assert player_instance.vel_x == -4
    assert player_instance.direction == "left"

# Testa se o Player movimenta para direita ao pressionar RIGHT.
def test_player_movimenta_direita(monkeypatch):
    monkeypatch.setattr(player, "PLAYER_SPEED", 4)

    keys = {
        pygame.K_LEFT: False,
        pygame.K_a: False,
        pygame.K_RIGHT: True,
        pygame.K_d: False,
        pygame.K_UP: False,
        pygame.K_w: False,
        pygame.K_SPACE: False,
        pygame.K_z: False,
        pygame.K_j: False,
        pygame.K_x: False,
    }

    monkeypatch.setattr(
        pygame.key,
        "get_pressed",
        lambda: keys
    )

    player_instance = player.Player(50, 100)
    player_instance.handle_input()

    assert player_instance.vel_x == 4
    assert player_instance.direction == "right"


def test_player_uses_second_jump_after_releasing_jump_key(monkeypatch):
    keys = {
        pygame.K_LEFT: False,
        pygame.K_a: False,
        pygame.K_RIGHT: False,
        pygame.K_d: False,
        pygame.K_UP: False,
        pygame.K_w: False,
        pygame.K_SPACE: False,
        pygame.K_z: False,
        pygame.K_j: False,
        pygame.K_x: False,
    }
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: keys)
    player_instance = player.Player(50, 100)
    player_instance.collect_powerup("double_jump")

    keys[pygame.K_SPACE] = True
    player_instance.handle_input()
    keys[pygame.K_SPACE] = False
    player_instance.handle_input()
    player_instance.vel_y = 0
    keys[pygame.K_SPACE] = True
    player_instance.handle_input()

    assert player_instance.vel_y == player.PLAYER_JUMP_VELOCITY
    assert player_instance.double_jump_used is True

    keys[pygame.K_SPACE] = False
    player_instance.handle_input()
    player_instance.vel_y = 0
    keys[pygame.K_SPACE] = True
    player_instance.handle_input()

    assert player_instance.vel_y == 0


def test_charged_shot_fires_on_release(monkeypatch):
    keys = {
        pygame.K_LEFT: False,
        pygame.K_a: False,
        pygame.K_RIGHT: False,
        pygame.K_d: False,
        pygame.K_UP: False,
        pygame.K_w: False,
        pygame.K_SPACE: False,
        pygame.K_z: False,
        pygame.K_j: False,
        pygame.K_x: False,
    }
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: keys)
    player_instance = player.Player(50, 100)
    player_instance.collect_powerup("charged_shot")

    keys[pygame.K_z] = True
    for _ in range(player.CHARGED_SHOT_FRAMES + 1):
        player_instance.handle_input()
    assert player_instance.bullets == []

    keys[pygame.K_z] = False
    player_instance.handle_input()

    assert len(player_instance.bullets) == 1
    assert player_instance.bullets[0].is_charged is True
    assert player_instance.bullets[0].damage == 3
    assert player_instance.bullets[0].size == (24, 10)


def test_shield_blocks_damage_until_timer_expires():
    player_instance = player.Player(50, 100)
    player_instance.collect_powerup("shield")

    for _ in range(player.SHIELD_DURATION_FRAMES):
        player_instance.update([])
        player_instance.take_damage(2)
        assert player_instance.health == 10

    player_instance.update([])
    player_instance.take_damage(2)

    assert player_instance.health == 8


def test_powerups_are_collected_and_carried_between_levels():
    first_level = level.build_level(0)
    assert {powerup.kind for powerup in first_level["powerups"]} == {"double_jump"}

    player_instance = first_level["player"]
    player_instance.collect_powerup("double_jump")
    player_instance.collect_powerup("charged_shot")

    next_level = level.build_level(
        1,
        current_health=8,
        powerup_state=player_instance.get_powerup_state(),
    )

    assert next_level["player"].health == 8
    assert next_level["player"].double_jump_unlocked is True
    assert next_level["player"].charged_shot_unlocked is True
    assert {powerup.kind for powerup in next_level["powerups"]} == {"charged_shot"}

    final_level = level.build_level(
        2,
        powerup_state=next_level["player"].get_powerup_state(),
    )
    assert final_level["player"].double_jump_unlocked is True
    assert final_level["player"].charged_shot_unlocked is True
    assert {powerup.kind for powerup in final_level["powerups"]} == {"shield"}


def test_update_world_collects_overlapping_powerup():
    player_instance = player.Player(50, 50)
    player_instance.handle_input = lambda: None
    powerup = entities.PowerUp(50, 50, "double_jump")
    world = {
        "player": player_instance,
        "tiles": [],
        "spikes": [],
        "health_items": [],
        "powerups": [powerup],
        "enemies": [],
        "enemy_bullets": [],
        "goal": None,
    }

    main.update_world(world, 0)

    assert player_instance.double_jump_unlocked is True
    assert world["powerups"] == []


def test_charged_bullet_kills_enemy_in_one_hit():
    player_instance = player.Player(0, 100)
    player_instance.handle_input = lambda: None
    player_instance.bullets.append(entities.Bullet(20, 50, "right", charged=True))
    target = enemy.Enemy(48, 50)
    world = {
        "player": player_instance,
        "tiles": [],
        "spikes": [],
        "health_items": [],
        "powerups": [],
        "enemies": [target],
        "enemy_bullets": [],
        "goal": None,
    }

    score, game_over, reached_goal = main.update_world(world, 0)

    assert score == 100
    assert game_over is False
    assert reached_goal is False
    assert world["enemies"] == []


def test_main_quits_pygame_when_runtime_error_occurs(monkeypatch):
    quit_calls = []
    monkeypatch.setattr(pygame, "init", lambda: None)
    monkeypatch.setattr(pygame, "quit", lambda: quit_calls.append(True))
    monkeypatch.setattr(pygame.display, "set_mode", lambda size: object())
    monkeypatch.setattr(pygame.display, "set_caption", lambda caption: None)
    monkeypatch.setattr(pygame.time, "Clock", lambda: object())
    monkeypatch.setattr(pygame.font, "SysFont", lambda *args, **kwargs: object())
    monkeypatch.setattr(main, "build_level", lambda level_index: {"test": True})

    def fail_to_poll_events():
        raise RuntimeError("event polling failed")

    monkeypatch.setattr(pygame.event, "get", fail_to_poll_events)

    with pytest.raises(RuntimeError, match="event polling failed"):
        main.main()

    assert quit_calls == [True]


