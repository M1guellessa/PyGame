from sys import exit
import pygame
from settings import GAME_WIDTH, GAME_HEIGHT, FPS, COLOR_BG, LEVELS
from level import build_level, apply_camera_scroll, draw_hud


def update_world(world, score):
    """Atualiza a lógica da fase atual e retorna (score, game_over, reached_goal)."""
    player = world["player"]
    tiles = world["tiles"]
    enemies = world["enemies"]
    enemy_bullets = world["enemy_bullets"]

    player.handle_input()
    player.update(tiles)
    apply_camera_scroll(world)

    # Projéteis do jogador
    for bullet in player.bullets[:]:
        bullet.update()
        if bullet.right < 0 or bullet.left > GAME_WIDTH or any(bullet.colliderect(t) for t in tiles):
            player.bullets.remove(bullet)
            continue

        for enemy in enemies[:]:
            if bullet.colliderect(enemy):
                enemy.health -= bullet.damage
                if bullet in player.bullets:
                    player.bullets.remove(bullet)
                if enemy.health <= 0:
                    enemies.remove(enemy)
                    score += 100
                break

    # Inimigos e projéteis inimigos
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

    # Espinhos e queda no abismo
    if any(player.colliderect(s) for s in world["spikes"]):
        player.take_damage(4)
    if player.top > GAME_HEIGHT:
        player.health = 0

    # Coleta de itens de cura
    for item in world["health_items"][:]:
        if player.colliderect(item):
            player.health = min(player.max_health, player.health + 4)
            world["health_items"].remove(item)
            score += 50

    for powerup in world["powerups"][:]:
        if player.colliderect(powerup):
            player.collect_powerup(powerup.kind)
            world["powerups"].remove(powerup)

    game_over = player.health <= 0
    reached_goal = bool(world["goal"] and player.colliderect(world["goal"]))
    return score, game_over, reached_goal


def render_world(window, font, world, score, level_index, total_levels, game_over, victory, transition_timer):
    """Desenha todas as camadas visuais, HUD e avisos de transição/fim de jogo."""
    window.fill(COLOR_BG)

    for tile in world["tiles"]:
        window.blit(tile.image, tile)
    for spike in world["spikes"]:
        window.blit(spike.image, spike)
    for item in world["health_items"]:
        window.blit(item.image, item)
    for powerup in world["powerups"]:
        powerup.draw(window)
    if world["goal"]:
        window.blit(world["goal"].image, world["goal"])

    for enemy in world["enemies"]:
        enemy.draw(window)
    for bullet in world["player"].bullets:
        bullet.draw(window)
    for e_bullet in world["enemy_bullets"]:
        e_bullet.draw(window)

    world["player"].draw(window)
    draw_hud(window, font, world["player"], score, level_index, total_levels)

    # Banner temporário ao iniciar uma nova fase
    if transition_timer > 0 and not game_over and not victory:
        banner = font.render(f"FASE {level_index + 1}", True, (255, 230, 80))
        window.blit(banner, (GAME_WIDTH // 2 - banner.get_width() // 2, GAME_HEIGHT // 2 - 40))

    if game_over or victory:
        overlay = pygame.Surface((GAME_WIDTH, GAME_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        window.blit(overlay, (0, 0))

        msg = "GAME OVER! Pressione R" if game_over else "JOGO ZERADO! Pressione R"
        text_surf = font.render(msg, True, (255, 255, 255))
        window.blit(text_surf, (GAME_WIDTH // 2 - text_surf.get_width() // 2, GAME_HEIGHT // 2))

    pygame.display.update()


def main():
    try:
        pygame.init()
        window = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))
        pygame.display.set_caption("Platformer Game - Pygame")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("consolas", 18, bold=True)

        total_levels = len(LEVELS)
        current_level = 0
        world = build_level(current_level)
        score = 0
        game_over = False
        victory = False
        transition_timer = 90  # Exibe "FASE 1" por 1.5s no início

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    exit()

                # Reinicia o jogo completo da Fase 1 ao pressionar R
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r and (game_over or victory):
                    current_level = 0
                    world = build_level(current_level)
                    score = 0
                    game_over = False
                    victory = False
                    transition_timer = 90

            if transition_timer > 0:
                transition_timer -= 1

            if not game_over and not victory:
                score, game_over, reached_goal = update_world(world, score)

                if reached_goal:
                    score += 250  # Bônus por concluir a fase
                    if current_level + 1 < total_levels:
                        current_level += 1
                        saved_hp = world["player"].health
                        powerup_state = world["player"].get_powerup_state()
                        world = build_level(
                            current_level,
                            current_health=saved_hp,
                            powerup_state=powerup_state,
                        )
                        transition_timer = 90
                    else:
                        victory = True

            render_world(
                window,
                font,
                world,
                score,
                current_level,
                total_levels,
                game_over,
                victory,
                transition_timer,
            )
            clock.tick(FPS)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()