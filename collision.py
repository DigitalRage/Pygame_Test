import pygame

def can_move_height(character, layer):
    height_diff = layer.z - character.z

    if height_diff >= 0:
        # Block on same or higher layers
        return False
    else:
        # Lower layer
        if abs(height_diff) > character.jump_power:
            return False  # too far to drop
        return True  # can drop


def pixel_collision(character, layer, mask=None):
    # Use the player foot hitbox for movement collision checks
    foot_mask = pygame.Mask(character.hitbox.size, fill=True)
    offset = (
        character.hitbox.left - layer.rect.left,
        character.hitbox.top - layer.rect.top
    )

    if mask is None:
        mask = layer.mask

    overlap = mask.overlap(foot_mask, offset)
    return overlap is not None


def get_visible_mask(layer, layers):
    visible = layer.mask.copy()
    for higher in layers:
        if higher.z <= layer.z:
            continue

        offset = (
            higher.rect.x - layer.rect.x,
            higher.rect.y - layer.rect.y
        )
        visible.erase(higher.mask, offset)

    return visible


def get_blocking_layers(character, layers):
    blocking = []
    for layer in layers:
        if layer.z > character.z:
            continue  # Ignore higher layers for collision

        if not pixel_collision(character, layer):
            continue

        if not can_move_height(character, layer):
            blocking.append(layer)

    return blocking


def check_collision(character, layers):
    return len(get_blocking_layers(character, layers)) > 0
