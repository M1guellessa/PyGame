import pygame
from settings import (
    GRAVITY,
    TERMINAL_VELOCITY,
    PLAYER_SPEED,
    PLAYER_JUMP_VELOCITY,
    CHARGED_SHOT_FRAMES,
    SHIELD_DURATION_FRAMES,
    COLOR_PLAYER,
    COLOR_PLAYER_VISOR,
    COLOR_SHIELD,
)
from entities import Bullet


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
        self.double_jump_unlocked = False
        self.double_jump_used = False
        self.jump_key_pressed = False
        self.charged_shot_unlocked = False
        self.charging_shot = False
        self.shot_charge_frames = 0
        self.shield_timer = 0

    def handle_input(self):
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
            self.direction = "left"
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED
            self.direction = "right"
        else:
            self.vel_x = 0

        jump_pressed = keys[pygame.K_UP] or keys[pygame.K_w] or keys[pygame.K_SPACE]
        jump_just_pressed = jump_pressed and not self.jump_key_pressed
        if jump_pressed and not self.jumping:
            self.vel_y = PLAYER_JUMP_VELOCITY
            self.jumping = True
        elif jump_just_pressed and self.double_jump_unlocked and not self.double_jump_used:
            self.vel_y = PLAYER_JUMP_VELOCITY
            self.double_jump_used = True
        self.jump_key_pressed = jump_pressed

        shoot_pressed = keys[pygame.K_z] or keys[pygame.K_j] or keys[pygame.K_x]
        if self.charged_shot_unlocked:
            if shoot_pressed:
                if self.charging_shot:
                    self.shot_charge_frames = min(
                        self.shot_charge_frames + 1,
                        CHARGED_SHOT_FRAMES,
                    )
                elif self.shoot_cooldown == 0 and len(self.bullets) < 4:
                    self.charging_shot = True
                    self.shot_charge_frames = 0
            elif self.charging_shot:
                charged = self.shot_charge_frames >= CHARGED_SHOT_FRAMES
                self._fire_bullet(charged)
                self.charging_shot = False
                self.shot_charge_frames = 0
        elif shoot_pressed and self.shoot_cooldown == 0 and len(self.bullets) < 4:
            self._fire_bullet()

    def _fire_bullet(self, charged=False):
        bullet_width = 24 if charged else 12
        bx = self.right if self.direction == "right" else self.left - bullet_width
        self.bullets.append(
            Bullet(
                bx,
                self.centery - (5 if charged else 2),
                self.direction,
                charged=charged,
            )
        )
        self.shoot_cooldown = 15

    def collect_powerup(self, kind):
        if kind == "double_jump":
            self.double_jump_unlocked = True
        elif kind == "charged_shot":
            self.charged_shot_unlocked = True
        elif kind == "shield":
            # Player timers tick before world collision checks run.
            self.shield_timer = max(self.shield_timer, SHIELD_DURATION_FRAMES + 1)

    def get_powerup_state(self):
        return {
            "double_jump_unlocked": self.double_jump_unlocked,
            "charged_shot_unlocked": self.charged_shot_unlocked,
            "shield_timer": self.shield_timer,
        }

    def apply_powerup_state(self, state):
        self.double_jump_unlocked = state["double_jump_unlocked"]
        self.charged_shot_unlocked = state["charged_shot_unlocked"]
        self.shield_timer = state["shield_timer"]

    def update(self, tiles):
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.shield_timer > 0:
            self.shield_timer -= 1

        # Eixo X: movimentação e colisão lateral
        self.x += self.vel_x
        for tile in tiles:
            if self.colliderect(tile):
                if self.vel_x > 0:
                    self.right = tile.left
                elif self.vel_x < 0:
                    self.left = tile.right

        # Eixo Y: gravidade e colisão vertical
        self.vel_y = min(self.vel_y + GRAVITY, TERMINAL_VELOCITY)
        self.y += self.vel_y

        self.jumping = True
        for tile in tiles:
            if self.colliderect(tile):
                if self.vel_y > 0:
                    self.bottom = tile.top
                    self.vel_y = 0
                    self.jumping = False
                    self.double_jump_used = False
                elif self.vel_y < 0:
                    self.top = tile.bottom
                    self.vel_y = 0

    def take_damage(self, amount):
        if self.shield_timer == 0 and self.invincible_timer == 0:
            self.health = max(0, self.health - amount)
            self.invincible_timer = 45

    def draw(self, surface):
        if self.shield_timer > 0:
            pygame.draw.rect(surface, COLOR_SHIELD, self.inflate(8, 8), 2, border_radius=10)

        if self.invincible_timer > 0 and (self.invincible_timer // 4) % 2 == 0:
            return

        pygame.draw.rect(surface, COLOR_PLAYER, self, border_radius=6)
        visor_x = self.right - 12 if self.direction == "right" else self.left + 2
        pygame.draw.rect(surface, COLOR_PLAYER_VISOR, (visor_x, self.y + 7, 10, 6), border_radius=2)
        if self.charging_shot:
            charge_width = int(28 * self.shot_charge_frames / CHARGED_SHOT_FRAMES)
            pygame.draw.rect(surface, (40, 40, 40), (self.x, self.top - 8, 28, 4))
            pygame.draw.rect(surface, COLOR_SHIELD, (self.x, self.top - 8, charge_width, 4))