import pygame
from character import Character
from ground import GroundLayer
from world import World

pygame.init()

screen = pygame.display.set_mode((800, 600))
clock = pygame.time.Clock()

world_layers = [
    GroundLayer("ground1.png", 0),
    GroundLayer("ground2.png", 3),
    GroundLayer("ground3.png", 5),
]

world = World(world_layers)
player = Character("player.png", 400, 300)

run = True
while run:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

    keys = pygame.key.get_pressed()

    # Update player with axis-aligned collisions
    player.update(keys, world, world.layers)

    # Draw
    screen.fill((0, 0, 0))
    for layer in world.layers:
        screen.blit(layer.image, layer.rect)
    screen.blit(player.image, player.rect)

    pygame.display.update()

pygame.quit()
