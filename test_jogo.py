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
