import pygame

def foot_collision(character, layer):
    foot_mask = pygame.Mask(character.hitbox.size, fill=True)
    offset = (
        character.hitbox.left - layer.rect.left,
        character.hitbox.top - layer.rect.top
    )
    return layer.mask.overlap(foot_mask, offset) is not None

def body_collision(character, layer, rect=None):
    target_rect = rect if rect else character.body_rect
    offset = (
        target_rect.left - layer.rect.left,
        target_rect.top - layer.rect.top
    )
    return layer.mask.overlap(character.body_mask, offset) is not None

def get_support_layer(character, layers):
    for layer in layers:
        if layer.z == character.z:
            if foot_collision(character, layer):
                return layer
    return None

def get_blocking_layers(character, layers, old_body_rect=None):
    blocking = []
    for layer in layers:
        # 1. If it's below us OR at our current height, it CANNOT block us.
        # This prevents getting stuck on the edge of the layer you are standing on.
        if layer.z <= character.z:
            continue

        # 2. If it's higher than us, check for body collision.
        if body_collision(character, layer):
            blocking.append(layer)
            
    return blocking

def check_collision(character, layers, old_body_rect=None):
    return len(get_blocking_layers(character, layers, old_body_rect)) > 0