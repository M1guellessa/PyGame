# Configurações da janela e grade
TILE_SIZE = 32
ROWS = 16
COLS = 16
GAME_WIDTH = TILE_SIZE * COLS   # 512px
GAME_HEIGHT = TILE_SIZE * ROWS  # 512px
FPS = 60

# Parâmetros de física e velocidade
GRAVITY = 0.4
TERMINAL_VELOCITY = 12
PLAYER_SPEED = 4
PLAYER_JUMP_VELOCITY = -11
BULLET_SPEED = 8
CHARGED_SHOT_FRAMES = 45
CHARGED_SHOT_DAMAGE = 3
SHIELD_DURATION_SECONDS = 3
SHIELD_DURATION_FRAMES = max(1, round(SHIELD_DURATION_SECONDS * FPS))

# Paleta de cores (RGB)
COLOR_BG = (24, 28, 44)
COLOR_TILE = (70, 95, 130)
COLOR_PLAYER = (0, 170, 255)
COLOR_PLAYER_VISOR = (255, 230, 80)
COLOR_ENEMY = (220, 60, 60)
COLOR_BULLET = (255, 240, 100)
COLOR_ENEMY_BULLET = (255, 90, 90)
COLOR_SPIKE = (200, 200, 210)
COLOR_HEALTH = (60, 220, 110)
COLOR_GOAL = (255, 215, 0)
COLOR_CHARGED_BULLET = (255, 120, 35)
COLOR_POWERUP_DOUBLE_JUMP = (70, 210, 255)
COLOR_POWERUP_CHARGED_SHOT = (255, 140, 50)
COLOR_POWERUP_SHIELD = (130, 120, 255)
COLOR_SHIELD = (110, 220, 255)

# Lista sequencial de fases:
# 'X' = Bloco sólido | 'P' = Jogador | 'E' = Inimigo
# 'S' = Espinho      | 'H' = Cura    | 'G' = Portal
# 'D' = Pulo duplo   | 'C' = Tiro carregado | 'B' = Escudo
LEVELS = [
    # FASE 1: Introdução e plataformas básicas
    [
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
        "X  P  D          XXXXX    SSS      XXXXX   X",
        "XXXXXXX                 XXXXXXX            X",
        "X         SSS                              X",
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    ],
    # FASE 2: Saltos sobre abismos e plataformas elevadas
    [
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
        "X                                                  X",
        "X                                                  X",
        "X                                                  X",
        "X                                  H           G   X",
        "X                                XXXXX       XXXX  X",
        "X                    E                             X",
        "X                  XXXXX                           X",
        "X         E                                        X",
        "X       XXXXX               XXXX         XXXX      X",
        "X                                                  X",
        "X  P C                               E             X",
        "XXXXXX          XXXX               XXXXX           X",
        "X                                                  X",
        "X                                                  X",
        "XXXXXXXX      XXXXXXXX      XXXXXXXXXX      XXXXXXXX",
    ],
    # FASE 3: Corredor de espinhos e emboscadas
    [
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
        "X                                                      X",
        "X                                                  G   X",
        "X                                                XXXXX X",
        "X                                      E               X",
        "X                            H       XXXXX             X",
        "X                          XXXXX                       X",
        "X                 E                                    X",
        "X               XXXXX                SSS               X",
        "X      E                           XXXXXXX             X",
        "X    XXXXX                                     E       X",
        "X P B                       E                XXXXX     X",
        "XXXXXX       SSS          XXXXX                        X",
        "X          XXXXXXX                                     X",
        "X                       SSSSSSSSSSSS                   X",
        "XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
    ],
]