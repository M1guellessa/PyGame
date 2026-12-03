import pygame
from main import load_image
import pytest
import main


# ==========================================
# 2. TESTE DE CARREGAMENTO DE IMAGENS (COM FALLBACK)
# ==========================================
def test_load_image_existing_file(monkeypatch):
    #Verifica se a imagem é carregada e redimensionada.
    pygame.init()
    pygame.display.set_mode((1, 1))

    main_image = pygame.Surface((50, 50), pygame.SRCALPHA)

    monkeypatch.setattr(
        "main.os.path.exists",
        lambda path: True
    )

    monkeypatch.setattr(
        "main.pygame.image.load",
        lambda path: main_image
    )

    img = load_image("imagem.png", (20, 30), (255, 0, 0))

    assert img.get_size() == (20, 30)


def test_load_image_fallback_rectangle(monkeypatch):
    #Verifica se a superfície substituta é criada.
    monkeypatch.setattr(
        "main.os.path.exists",
        lambda path: False
    )

    img = load_image(
        "inexistente.png",
        (30, 40),
        (255, 0, 0)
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
def test_tile_posicao_inicial(monkeypatch):
    monkeypatch.setattr(main, "TILE_SIZE", 32)

    image = object()
    tile = main.Tile(10, 20, image)

    assert tile.x == 10
    assert tile.y == 20


# Testa se o Tile possui largura e altura iguais ao TILE_SIZE.
def test_tile_dimensoes(monkeypatch):
    monkeypatch.setattr(main, "TILE_SIZE", 32)

    tile = main.Tile(10, 20, object())

    assert tile.width == 32
    assert tile.height == 32

# ==========================================
# TESTES DA CLASSE BULLET/tiros
# ==========================================
# Testa se a Bullet é criada na posição X e Y informada.
def test_bullet_posicao_inicial():
    bullet = main.Bullet(50, 100, "right")

    assert bullet.x == 50
    assert bullet.y == 100


# Testa se a Bullet possui largura 12 e altura 6.
def test_bullet_dimensoes():
    bullet = main.Bullet(50, 100, "right")

    assert bullet.width == 12
    assert bullet.height == 6


# Testa se a velocidade da Bullet é positiva quando direcionada para direita.
def test_bullet_velocidade_direita(monkeypatch):
    monkeypatch.setattr(main, "BULLET_SPEED", 10)

    bullet = main.Bullet(50, 100, "right")

    assert bullet.vel_x == 10


# Testa se a velocidade da Bullet é negativa quando direcionada para esquerda.
def test_bullet_velocidade_esquerda(monkeypatch):
    monkeypatch.setattr(main, "BULLET_SPEED", 10)

    bullet = main.Bullet(50, 100, "left")

    assert bullet.vel_x == -10  

# ==========================================
# TESTES DO METODO DRAW
# ==========================================

# Testa se o draw utiliza a superfície, a cor do jogador e a Bullet correta.
def test_bullet_draw_utiliza_cor_jogador(monkeypatch):
    bullet = main.Bullet(50, 100, "right")

    surface = object()
    chamadas = []

    monkeypatch.setattr(main, "COLOR_BULLET", (255, 0, 0))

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
    enemy = main.Enemy(50, 100)

    assert enemy.x == 50
    assert enemy.y == 100


# Testa se o Enemy possui largura e altura de 30 pixels.
def test_enemy_dimensoes():
    enemy = main.Enemy(50, 100)

    assert enemy.width == 30
    assert enemy.height == 30

# Testa se os atributos iniciais do Enemy estão corretos.
def test_enemy_atributos_iniciais():
    enemy = main.Enemy(50, 100)

    assert enemy.vel_x == -1.5
    assert enemy.vel_y == 0
    assert enemy.direction == "left"
    assert enemy.health == 3
    assert enemy.shoot_cooldown == 90    

# Testa se o Enemy para de cair ao colidir com o chão.
def test_enemy_colisao_com_chao(monkeypatch):
    monkeypatch.setattr(main, "GRAVITY", 1)

    enemy = main.Enemy(10, 1)
    enemy.vel_x = 0

    tile = pygame.Rect(0, 30, 100, 20)

    enemy.update([tile], [])

    assert enemy.bottom == tile.top
    assert enemy.vel_y == 0

# ==========================================
# TESTES DA CLASSE PLAYER
# ==========================================

# Testa se o Player é criado na posição X e Y informada.
def test_player_posicao_inicial():
    player = main.Player(50, 100)

    assert player.x == 50
    assert player.y == 100

# Testa se o Player possui largura 28 e altura 36.
def test_player_dimensoes():
    player = main.Player(50, 100)

    assert player.width == 28
    assert player.height == 36


# Testa se os atributos iniciais do Player estão corretos.
def test_player_atributos_iniciais():
    player = main.Player(50, 100)

    assert player.vel_x == 0
    assert player.vel_y == 0
    assert player.direction == "right"
    assert player.jumping is False
    assert player.max_health == 10
    assert player.health == 10
    assert player.invincible_timer == 0
    assert player.shoot_cooldown == 0
    assert player.bullets == []

# Testa se o Player movimenta para esquerda ao pressionar LEFT.
def test_player_movimenta_esquerda(monkeypatch):
    monkeypatch.setattr(main, "PLAYER_SPEED", 4)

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

    player = main.Player(50, 100)
    player.handle_input()

    assert player.vel_x == -4
    assert player.direction == "left"

# Testa se o Player movimenta para direita ao pressionar RIGHT.
def test_player_movimenta_direita(monkeypatch):
    monkeypatch.setattr(main, "PLAYER_SPEED", 4)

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

    player = main.Player(50, 100)
    player.handle_input()

    assert player.vel_x == 4
    assert player.direction == "right"


