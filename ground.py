import pygame
class GroundLayer:
    def __init__(self, image_path, z):
        self.image = pygame.image.load(image_path).convert_alpha()
        self.rect = self.image.get_rect(topleft=(0, 0))
        self.mask = pygame.mask.from_surface(self.image, 1)
        self.z = z
    def scroll(self, dx, dy):
        self.rect.x += dx
        self.rect.y += dy