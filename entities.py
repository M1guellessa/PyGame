import os
import warnings
import pygame
from settings import (
    TILE_SIZE,
    BULLET_SPEED,
    CHARGED_SHOT_DAMAGE,
    COLOR_BULLET,
    COLOR_ENEMY_BULLET,
    COLOR_CHARGED_BULLET,
    COLOR_POWERUP_DOUBLE_JUMP,
    COLOR_POWERUP_CHARGED_SHOT,
    COLOR_POWERUP_SHIELD,
)


def load_image(path, size, fallback_color, is_spike=False):
    """Carrega uma imagem PNG se existir; caso contrário, gera um sprite geométrico."""
    if os.path.exists(path):
        try:
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.scale(img, size)
        except pygame.error as error:
            warnings.warn(
                f"Não foi possível carregar a imagem {path!r}; usando fallback: {error}",
                RuntimeWarning,
                stacklevel=2,
            )

    surf = pygame.Surface(size, pygame.SRCALPHA)
    w, h = size
    if is_spike:
        pygame.draw.polygon(surf, fallback_color, [(0, h), (w // 2, 4), (w, h)])
    else:
        pygame.draw.rect(surf, fallback_color, (0, 0, w, h), border_radius=4)
        pygame.draw.rect(surf, (255, 255, 255), (0, 0, w, h), 2, border_radius=4)
    return surf


class Tile(pygame.Rect):
    def __init__(self, x, y, image, width=TILE_SIZE, height=TILE_SIZE):
        super().__init__(x, y, width, height)
        self.image = image


class PowerUp(pygame.Rect):
    COLORS = {
        "double_jump": COLOR_POWERUP_DOUBLE_JUMP,
        "charged_shot": COLOR_POWERUP_CHARGED_SHOT,
        "shield": COLOR_POWERUP_SHIELD,
    }

    def __init__(self, x, y, kind):
        super().__init__(x + 6, y + 6, 20, 20)
        self.kind = kind
        self.color = self.COLORS[kind]

    def draw(self, surface):
        pygame.draw.polygon(
            surface,
            self.color,
            (
                (self.centerx, self.top),
                (self.right, self.centery),
                (self.centerx, self.bottom),
                (self.left, self.centery),
            ),
        )
        pygame.draw.circle(surface, (255, 255, 255), self.center, 3)


class Bullet(pygame.Rect):
    def __init__(self, x, y, direction, is_enemy=False, charged=False):
        size = (24, 10) if charged else (12, 6)
        super().__init__(x, y, *size)
        self.direction = direction
        self.is_enemy = is_enemy
        self.is_charged = charged
        self.damage = CHARGED_SHOT_DAMAGE if charged else 1
        speed = BULLET_SPEED * 0.65 if is_enemy else BULLET_SPEED
        self.vel_x = speed if direction == "right" else -speed

    def update(self):
        self.x += self.vel_x

    def draw(self, surface):
        if self.is_enemy:
            color = COLOR_ENEMY_BULLET
        else:
            color = COLOR_CHARGED_BULLET if self.is_charged else COLOR_BULLET
        pygame.draw.ellipse(surface, color, self)