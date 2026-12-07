import pygame
from settings import GRAVITY, TERMINAL_VELOCITY, COLOR_ENEMY
from entities import Bullet


class Enemy(pygame.Rect):
    def __init__(self, x, y):
        super().__init__(x, y, 30, 30)
        self.vel_x = -1.5
        self.vel_y = 0
        self.direction = "left"
        self.health = 3
        self.shoot_cooldown = 90

    def update(self, tiles, enemy_bullets):
        # Gravidade
        self.vel_y = min(self.vel_y + GRAVITY, TERMINAL_VELOCITY)
        self.y += self.vel_y
        for tile in tiles:
            if self.colliderect(tile) and self.vel_y > 0:
                self.bottom = tile.top
                self.vel_y = 0

        # Patrulha horizontal
        self.x += self.vel_x
        hit_wall = False
        for tile in tiles:
            if self.colliderect(tile):
                hit_wall = True
                if self.vel_x > 0:
                    self.right = tile.left
                elif self.vel_x < 0:
                    self.left = tile.right

        # Sensor de abismo à frente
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
        eye_x = self.right - 10 if self.direction == "right" else self.left + 4
        pygame.draw.rect(surface, (255, 255, 255), (eye_x, self.y + 8, 6, 6))