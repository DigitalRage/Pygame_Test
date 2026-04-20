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
    """
    Finds the highest layer currently under the player's feet 
    that is at or below their current Z.
    """
    support = None
    for layer in layers:
        # Must be touching the layer and layer cannot be above the player's feet
        if layer.z <= character.z and foot_collision(character, layer):
            if support is None or layer.z > support.z:
                support = layer
    return support

def get_blocking_layers(character, layers, old_body_rect=None):
    blocking = []
    for layer in layers:
        # 1. If the layer is below our current feet, it's ground, not a wall.
        # This allows walking off ledges or moving between layers seamlessly.
        if layer.z < character.z:
            continue

        # 2. Check if our body is actually hitting the mask
        if not body_collision(character, layer):
            continue

        # 3. If it's the layer we are currently standing on:
        if layer.z == character.z:
            # It only blocks us if we are moving INTO a new part of the mask
            # that we weren't touching before (treating that part as a wall).
            if old_body_rect is not None:
                if not body_collision(character, layer, old_body_rect):
                    blocking.append(layer)
            continue

        # 4. If the layer is strictly higher than us, it's a wall.
        if layer.z > character.z:
            blocking.append(layer)
            
    return blocking