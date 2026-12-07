import pygame
from settings import (
    TILE_SIZE,
    GAME_WIDTH,
    LEVELS,
    COLOR_TILE,
    COLOR_SPIKE,
    COLOR_HEALTH,
    COLOR_GOAL,
)
from entities import Tile, PowerUp, load_image
from player import Player
from enemy import Enemy


def build_level(level_index=0, current_health=None, powerup_state=None):
    """Instancia as entidades da fase indicada pelo índice em LEVELS."""
    level_map = LEVELS[level_index]

    tile_img = load_image("assets/tile.png", (TILE_SIZE, TILE_SIZE), COLOR_TILE)
    spike_img = load_image("assets/spike.png", (TILE_SIZE, TILE_SIZE), COLOR_SPIKE, is_spike=True)
    health_img = load_image("assets/health.png", (20, 20), COLOR_HEALTH)
    goal_img = load_image("assets/goal.png", (TILE_SIZE, TILE_SIZE), COLOR_GOAL)

    tiles = []
    spikes = []
    health_items = []
    powerups = []
    enemies = []
    goal = None
    player = None

    for row_idx, row in enumerate(level_map):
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
                health_items.append(Tile(x + 6, y + 6, health_img, width=20, height=20))
            elif cell in ("D", "C", "B"):
                kind = {
                    "D": "double_jump",
                    "C": "charged_shot",
                    "B": "shield",
                }[cell]
                powerups.append(PowerUp(x, y, kind))
            elif cell == "G":
                goal = Tile(x, y, goal_img)

    # Mantém a vida atual do jogador ao avançar de fase
    if player and current_health is not None:
        player.health = current_health
    if player and powerup_state is not None:
        player.apply_powerup_state(powerup_state)

    return {
        "player": player,
        "tiles": tiles,
        "spikes": spikes,
        "health_items": health_items,
        "powerups": powerups,
        "enemies": enemies,
        "goal": goal,
        "enemy_bullets": [],
    }


def apply_camera_scroll(world):
    """Desloca os elementos do mundo horizontalmente para manter o jogador enquadrado."""
    player = world["player"]
    scroll_x = 0
    left_boundary = GAME_WIDTH // 3
    right_boundary = GAME_WIDTH - (GAME_WIDTH // 3)

    if player.x > right_boundary and player.vel_x > 0:
        scroll_x = right_boundary - player.x
    elif player.x < left_boundary and player.vel_x < 0:
        scroll_x = left_boundary - player.x

    if scroll_x != 0:
        player.x += scroll_x
        groups = (
            world["tiles"],
            world["spikes"],
            world["health_items"],
            world["powerups"],
            world["enemies"],
            player.bullets,
            world["enemy_bullets"],
        )
        for group in groups:
            for obj in group:
                obj.x += scroll_x
        if world["goal"]:
            world["goal"].x += scroll_x


def draw_hud(surface, font, player, score, level_index, total_levels):
    """Renderiza a barra de vida, fase atual e pontuação no topo da tela."""
    pygame.draw.rect(surface, (40, 40, 40), (16, 16, 154, 18), border_radius=4)
    hp_width = int((player.health / player.max_health) * 150)
    pygame.draw.rect(surface, COLOR_HEALTH, (18, 18, hp_width, 14), border_radius=3)
    pygame.draw.rect(surface, (255, 255, 255), (16, 16, 154, 18), 2, border_radius=4)

    stage_text = font.render(f"FASE {level_index + 1}/{total_levels}", True, (255, 230, 80))
    surface.blit(stage_text, (GAME_WIDTH // 2 - stage_text.get_width() // 2, 16))

    score_text = font.render(f"SCORE: {score}", True, (255, 255, 255))
    surface.blit(score_text, (GAME_WIDTH - 140, 16))