import os
from sys import exit

try:
    import pygame

except ImportError:
    print("Não foi possível importar pygame.")
    exit()

# ==========================================
# 1. CONFIGURAÇÕES GERAIS E CONSTANTES
# ==========================================
pygame.init()

TILE_SIZE = 32
ROWS = 16
COLS = 16
GAME_WIDTH = TILE_SIZE * COLS   # 512px
GAME_HEIGHT = TILE_SIZE * ROWS  # 512px
FPS = 60

# Física
GRAVITY = 0.5
FRICTION = 0.4
PLAYER_SPEED = 4
PLAYER_JUMP_VELOCITY = -11
BULLET_SPEED = 8

# Cores (usadas no HUD e nos sprites de fallback)
COLOR_BG = (24, 28, 44)
COLOR_TILE = (70, 95, 130)
COLOR_TILE_BORDER = (120, 160, 210)
COLOR_PLAYER = (0, 170, 255)
COLOR_PLAYER_VISOR = (255, 230, 80)
COLOR_ENEMY = (220, 60, 60)
COLOR_BULLET = (255, 240, 100)
COLOR_ENEMY_BULLET = (255, 90, 90)
COLOR_SPIKE = (200, 200, 210)
COLOR_HEALTH = (60, 220, 110)

window = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
pygame.display.set_caption("Platformer Game - Pygame")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18, bold=True)


# ==========================================
# 2. CARREGAMENTO DE IMAGENS (COM FALLBACK)
# ==========================================
def load_image(path, size, fallback_color, is_spike=False):
    """Carrega uma imagem PNG se existir; caso contrário, gera um sprite geométrico."""

    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.scale(img, size)

        except pygame.error:
            print(f"Erro ao carregar imagem: {path}")

    surf = pygame.Surface(size, pygame.SRCALPHA)
    w, h = size

    if is_spike:
        pygame.draw.polygon(surf, fallback_color, [(0, h), (w // 2, 4), (w, h)])
    else:
        pygame.draw.rect(surf, fallback_color, (0, 0, w, h), border_radius=4)
        pygame.draw.rect(surf, (255, 255, 255), (0, 0, w, h), 2, border_radius=4)

    return surf

# ==========================================
# 3. MAPA DO NÍVEL (TILEMAP)
# ==========================================
# Legenda:
# 'X' = Bloco sólido | 'P' = Jogador | 'E' = Inimigo
# 'S' = Espinho      | 'H' = Item de Vida | 'G' = Portal de Vitória
LEVEL_MAP = [
    "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    "X                                          X",
    "X                                          X",
    "X                                     G    X",
    "X                                   XXXXX  X",
    "X                        H                 X",
    "X                      XXXXX               X",
    "X               E                          X",
    "X             XXXXX           XXXX         X",
    "X      H                                   X",
    "X    XXXXX                                 X",
    "X                  E                 E     X",
    "X  P             XXXXX    SSS      XXXXX   X",
    "XXXXXXX                 XXXXXXX            X",
    "X         SSS                              X",
    "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
]


# ==========================================
# 4. CLASSES DO JOGO
# ==========================================
class Tile(pygame.Rect):
    def __init__(self, x, y, image):
        super().__init__(x, y, TILE_SIZE, TILE_SIZE)
        self.image = image


class Bullet(pygame.Rect):
    def __init__(self, x, y, direction, is_enemy=False):
        super().__init__(x, y, 12, 6)
        self.direction = direction
        self.is_enemy = is_enemy
        self.vel_x = BULLET_SPEED if direction == "right" else -BULLET_SPEED
        if is_enemy:
            self.vel_x *= 0.65

    def update(self):
        self.x += self.vel_x

    def draw(self, surface):
        color = COLOR_ENEMY_BULLET if self.is_enemy else COLOR_BULLET
        pygame.draw.ellipse(surface, color, self)


class Enemy(pygame.Rect):
    def __init__(self, x, y):
        super().__init__(x, y, 30, 30)
        self.vel_x = -1.5
        self.vel_y = 0
        self.direction = "left"
        self.health = 3
        self.shoot_cooldown = 90

    def update(self, tiles, enemy_bullets):
        # Gravidade no inimigo
        self.vel_y += GRAVITY
        self.y += self.vel_y
        for tile in tiles:
            if self.colliderect(tile):
                if self.vel_y > 0:
                    self.bottom = tile.top
                    self.vel_y = 0

        # Patrulha horizontal e inversão ao bater na parede
        self.x += self.vel_x
        hit_wall = False
        for tile in tiles:
            if self.colliderect(tile):
                hit_wall = True
                if self.vel_x > 0:
                    self.right = tile.left
                elif self.vel_x < 0:
                    self.left = tile.right

        # Verifica se há chão à frente para não cair da plataforma
        look_ahead_x = self.right + 4 if self.vel_x > 0 else self.left - 4
        ground_ahead = any(tile.collidepoint(look_ahead_x, self.bottom + 4) for tile in tiles)

        if hit_wall or not ground_ahead:
            self.vel_x *= -1
            self.direction = "right" if self.vel_x > 0 else "left"

        # Disparo periódico
        self.shoot_cooldown -= 1
        if self.shoot_cooldown <= 0:
            bx = self.right if self.direction == "right" else self.left - 12
            enemy_bullets.append(Bullet(bx, self.centery, self.direction, is_enemy=True))
            self.shoot_cooldown = 120

    def draw(self, surface):
        pygame.draw.rect(surface, COLOR_ENEMY, self, border_radius=5)
        # Olho do inimigo indicando direção
        eye_x = self.right - 10 if self.direction == "right" else self.left + 4
        pygame.draw.rect(surface, (255, 255, 255), (eye_x, self.y + 8, 6, 6))


class Player(pygame.Rect):
    def __init__(self, x, y):
        super().__init__(x, y, 28, 36)
        self.vel_x = 0
        self.vel_y = 0
        self.direction = "right"
        self.jumping = False
        self.max_health = 10
        self.health = self.max_health
        self.invincible_timer = 0
        self.shoot_cooldown = 0
        self.bullets = []

    def handle_input(self):
        keys = pygame.key.get_pressed()

        # Movimento Horizontal
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.direction = "left"
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.direction = "right"
        else:
            self.vel_x = 0

        # Pulo
        if (keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_SPACE]) and not self.jumping:
            self.vel_y = PLAYER_JUMP_VELOCITY
            self.jumping = True

        # Disparo
        if (keys[pygame.K_z] or keys[pygame.K_j] or keys[pygame.K_x]) and self.shoot_cooldown == 0:
            if len(self.bullets) < 4:  # Máximo de 4 tiros simultâneos na tela
                bx = self.right if self.direction == "right" else self.left - 12
                self.bullets.append(Bullet(bx, self.centery - 2, self.direction))
                self.shoot_cooldown = 15

    def update(self, tiles):
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # 1. Aplica movimento horizontal e resolve colisões no eixo X
        self.x += self.vel_x
        for tile in tiles:
            if self.colliderect(tile):
                if self.vel_x > 0:
                    self.right = tile.left
                elif self.vel_x < 0:
                    self.left = tile.right

        # 2. Aplica gravidade e resolve colisões no eixo Y
        self.vel_y += GRAVITY
        if self.vel_y > 12:  # Velocidade terminal
            self.vel_y = 12
        self.y += self.vel_y

        self.jumping = True
        for tile in tiles:
            if self.colliderect(tile):
                if self.vel_y > 0:  # Caindo no chão
                    self.bottom = tile.top
                    self.vel_y = 0
                    self.jumping = False
                elif self.vel_y < 0:  # Batendo a cabeça no teto
                    self.top = tile.bottom
                    self.vel_y = 0

    def take_damage(self, amount):
        if self.invincible_timer == 0:
            self.health = max(0, self.health - amount)
            self.invincible_timer = 45  # ~0.75 segundos de invencibilidade

    def draw(self, surface):
        # Pisca quando está invencível após tomar dano
        if self.invincible_timer > 0 and (self.invincible_timer // 4) % 2 == 0:
            return

        pygame.draw.rect(surface, COLOR_PLAYER, self, border_radius=6)
        visor_x = self.right - 12 if self.direction == "right" else self.left + 2
        pygame.draw.rect(surface, COLOR_PLAYER_VISOR, (visor_x, self.y + 7, 10, 6), border_radius=2)


# ==========================================
# 5. INICIALIZAÇÃO DO MUNDO E CÂMERA
# ==========================================
def build_level():
    tile_img = load_image("assets/tile.png", (TILE_SIZE, TILE_SIZE), COLOR_TILE)
    spike_img = load_image("assets/spike.png", (TILE_SIZE, TILE_SIZE), COLOR_SPIKE, is_spike=True)
    health_img = load_image("assets/health.png", (20, 20), COLOR_HEALTH)
    goal_img = load_image("assets/goal.png", (TILE_SIZE, TILE_SIZE), (255, 215, 0))

    tiles = []
    spikes = []
    health_items = []
    enemies = []
    goal = None
    player = None

    for row_idx, row in enumerate(LEVEL_MAP):
        for col_idx, cell in enumerate(row):
            x = col_idx * TILE_SIZE
            y = row_idx * TILE_SIZE

            if cell == "X":
                tiles.append(Tile(x, y, tile_img))
            elif cell == "P":
                player = Player(x, y - 4)
            elif cell == "E":
                enemies.append(Enemy(x, y + 2))
            elif cell == "S":
                spikes.append(Tile(x, y, spike_img))
            elif cell == "H":
                health_items.append(Tile(x + 6, y + 6, health_img))
            elif cell == "G":
                goal = Tile(x, y, goal_img)

    return player, tiles, spikes, health_items, enemies, goal


def apply_camera_scroll(player, tiles, spikes, health_items, enemies, enemy_bullets, goal):
    """Mantém o jogador centralizado horizontalmente deslocando os objetos do cenário."""
    scroll_x = 0
    left_boundary = GAME_WIDTH // 3
    right_boundary = GAME_WIDTH - (GAME_WIDTH // 3)

    if player.x > right_boundary and player.vel_x > 0:
        scroll_x = right_boundary - player.x
    elif player.x < left_boundary and player.vel_x < 0:
        scroll_x = left_boundary - player.x

    if scroll_x != 0:
        player.x += scroll_x
        for group in (tiles, spikes, health_items, enemies, player.bullets, enemy_bullets):
            for obj in group:
                obj.x += scroll_x
        if goal:
            goal.x += scroll_x


def draw_hud(surface, player, score):
    # Fundo da barra de vida
    pygame.draw.rect(surface, (40, 40, 40), (16, 16, 154, 18), border_radius=4)
    hp_width = int((player.health / player.max_health) * 150)
    pygame.draw.rect(surface, COLOR_HEALTH, (18, 18, hp_width, 14), border_radius=3)
    pygame.draw.rect(surface, (255, 255, 255), (16, 16, 154, 18), 2, border_radius=4)

    score_text = font.render(f"SCORE: {score}", True, (255, 255, 255))
    surface.blit(score_text, (GAME_WIDTH - 140, 16))


# ==========================================
# 6. LOOP PRINCIPAL DO JOGO
# ==========================================
def main():
    player, tiles, spikes, health_items, enemies, goal = build_level()
    enemy_bullets = []
    score = 0
    game_over = False
    victory = False

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            # Reiniciar jogo ao pressionar R no fim da partida
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r and (game_over or victory):
                player, tiles, spikes, health_items, enemies, goal = build_level()
                enemy_bullets.clear()
                score = 0
                game_over = False
                victory = False

        if not game_over and not victory:
            # Atualização do jogador
            player.handle_input()
            player.update(tiles)

            # Atualização da câmera
            apply_camera_scroll(player, tiles, spikes, health_items, enemies, enemy_bullets, goal)

            # Atualização das balas do jogador
            for bullet in player.bullets[:]:
                bullet.update()
                if bullet.right < 0 or bullet.left > GAME_WIDTH or any(bullet.colliderect(t) for t in tiles):
                    player.bullets.remove(bullet)
                    continue

                for enemy in enemies[:]:
                    if bullet.colliderect(enemy):
                        enemy.health -= 1
                        if bullet in player.bullets:
                            player.bullets.remove(bullet)
                        if enemy.health <= 0:
                            enemies.remove(enemy)
                            score += 100
                        break

            # Atualização dos inimigos e tiros inimigos
            for enemy in enemies:
                enemy.update(tiles, enemy_bullets)
                if player.colliderect(enemy):
                    player.take_damage(2)

            for e_bullet in enemy_bullets[:]:
                e_bullet.update()
                if e_bullet.right < 0 or e_bullet.left > GAME_WIDTH or any(e_bullet.colliderect(t) for t in tiles):
                    enemy_bullets.remove(e_bullet)
                elif e_bullet.colliderect(player):
                    player.take_damage(2)
                    enemy_bullets.remove(e_bullet)

            # Colisão com espinhos e queda no abismo
            if any(player.colliderect(s) for s in spikes) or player.top > GAME_HEIGHT:
                player.take_damage(4)
                if player.top > GAME_HEIGHT:
                    player.health = 0

            # Coleta de itens de vida
            for item in health_items[:]:
                if player.colliderect(item):
                    player.health = min(player.max_health, player.health + 4)
                    health_items.remove(item)
                    score += 50

            # Condições de fim de jogo
            if player.health <= 0:
                game_over = True
            elif goal and player.colliderect(goal):
                victory = True

        # ==========================================
        # RENDERIZAÇÃO
        # ==========================================
        window.fill(COLOR_BG)

        for tile in tiles:
            window.blit(tile.image, tile)
        for spike in spikes:
            window.blit(spike.image, spike)
        for item in health_items:
            pygame.draw.rect(window, COLOR_HEALTH, (item.x, item.y, 20, 20), border_radius=4)
        if goal:
            pygame.draw.rect(window, (255, 215, 0), goal, border_radius=6)

        for enemy in enemies:
            enemy.draw(window)
        for bullet in player.bullets:
            bullet.draw(window)
        for e_bullet in enemy_bullets:
            e_bullet.draw(window)

        player.draw(window)
        draw_hud(window, player, score)

        if game_over or victory:
            overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 170))
            window.blit(overlay, (0, 0))

            msg = "GAME OVER! Pressione R" if game_over else "FASE CONCLUIDA! Pressione R"
            text_surf = font.render(msg, True, (255, 255, 255))
            window.blit(text_surf, (GAME_WIDTH // 2 - text_surf.get_width() // 2, GAME_HEIGHT // 2))

        pygame.display.update()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
