import pygame
from character import Character
from ground import GroundLayer
from world import World

pygame.init()
screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()

# Example Z-layers. Ensure the bottom-most floor is Z=0.
world_layers = [
    GroundLayer("ground1.png", 0),
    GroundLayer("ground2.png", 10),
    GroundLayer("ground3.png", 20),
]

world = World(world_layers)
player = Character("player.png", 400, 300)

run = True
while run:
    dt = clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: run = False

    player.update(pygame.key.get_pressed(), world, world.layers)

    screen.fill((40, 40, 40))
    # Depth sorting: Draw lower layers before higher layers.
    for layer in sorted(world.layers, key=lambda l: l.z):
        screen.blit(layer.image, layer.rect)
    
    screen.blit(player.image, player.rect)
    pygame.display.update()

pygame.quit()