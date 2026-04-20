import pygame

# A single giant PNG layer (background, cliff, bridge, etc.)
class GroundLayer:
    def __init__(self, image_path, z):
        # Load the large PNG map layer
        self.image = pygame.image.load(image_path).convert_alpha()

        # The map always starts at (0,0)
        self.rect = self.image.get_rect(topleft=(0, 0))

        # Pixel-perfect collision mask (ignore fully transparent pixels)
        self.mask = pygame.mask.from_surface(self.image, 1)

        # Height layer (FFT-style)
        self.z = z

    def scroll(self, dx, dy):
        # Move the layer relative to the player
        self.rect.x += dx
        self.rect.y += dy
