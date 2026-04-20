import pygame
from collision import check_collision, get_blocking_layers, get_support_layer, foot_collision

class Character(pygame.sprite.Sprite):
    def __init__(self, image_path, x, y):
        super().__init__()

        # Load sprite
        self.image = pygame.image.load(image_path).convert_alpha()
        self.rect = self.image.get_rect(center=(400, 300))  # stays centered on screen

        # World position (REAL position)
        self.world_x = x
        self.world_y = y

        # Pixel-perfect mask (ignore fully transparent pixels)
        self.mask = pygame.mask.from_surface(self.image, 1)

        # Foot hitbox used for floor support
        foot_width = max(20, self.rect.width * 2 // 5)
        foot_height = max(10, self.rect.height // 5)
        self.hitbox = pygame.Rect(0, 0, foot_width, foot_height)

        # Body hitbox used for wall collision, above the feet
        body_width = max(20, self.rect.width * 2 // 3)
        body_height = max(20, self.rect.height * 2 // 3)
        self.body_rect = pygame.Rect(0, 0, body_width, body_height)
        self.body_mask = pygame.Mask(self.body_rect.size, fill=True)
        self.update_hitbox()

        # Height system
        self.z = 0
        self.jump_power = 12
        self.vertical_speed = 0
        self.gravity = 1
        self.is_jumping = False

        # Jump button state
        self.jump_pressed = False

        # Movement speed
        self.speed = 5

    def update_hitbox(self):
        # Foot hitbox follows the player's feet
        self.hitbox.centerx = self.rect.centerx
        self.hitbox.bottom = self.rect.bottom

        # Body hitbox follows the upper body for wall collisions
        self.body_rect.centerx = self.rect.centerx
        self.body_rect.bottom = self.rect.bottom - self.hitbox.height

    def start_jump(self):
        if not self.is_jumping:
            self.is_jumping = True
            self.vertical_speed = self.jump_power

    def handle_jump_input(self, keys):
        if keys[pygame.K_SPACE] and not self.jump_pressed:
            self.start_jump()
            self.jump_pressed = True

        if not keys[pygame.K_SPACE]:
            self.jump_pressed = False

    def is_supported(self, layers):
        return get_support_layer(self, layers) is not None

    def find_landing_layer(self, layers, old_z):
        candidates = []
        for layer in layers:
            if not foot_collision(self, layer):
                continue
            if layer.z < old_z and layer.z >= self.z:
                candidates.append(layer)

        if not candidates:
            return None

        return max(candidates, key=lambda layer: layer.z)

    def apply_gravity(self, layers):
        is_supported = self.is_supported(layers)
        if not self.is_jumping and self.z > 0 and is_supported:
            return

        if not self.is_jumping and self.z > 0 and not is_supported:
            self.is_jumping = True
            self.vertical_speed = 0

        if self.is_jumping:
            old_z = self.z
            self.z += self.vertical_speed
            self.vertical_speed -= self.gravity

            if self.vertical_speed < 0:
                landing_layer = self.find_landing_layer(layers, old_z)
                if landing_layer is not None:
                    self.z = landing_layer.z
                    self.is_jumping = False
                    self.vertical_speed = 0
                    return

            if self.z <= 0:
                self.z = 0
                self.is_jumping = False
                self.vertical_speed = 0

    def move(self, dx, dy, world):
        # Move world visually
        world.scroll(-dx, -dy)

        # Move player logically
        self.world_x += dx
        self.world_y += dy

    def try_move(self, dx, dy, world, layers):
        if dx == 0 and dy == 0:
            return

        old_positions = [(layer.rect.x, layer.rect.y) for layer in world.layers]
        old_world_x = self.world_x
        old_world_y = self.world_y
        old_body_rect = self.body_rect.copy()

        self.move(dx, dy, world)
        self.update_hitbox()

        if check_collision(self, layers, old_body_rect):
            # Roll back only this axis movement
            for layer, (ox, oy) in zip(world.layers, old_positions):
                layer.rect.x = ox
                layer.rect.y = oy
            self.world_x = old_world_x
            self.world_y = old_world_y
            self.update_hitbox()

    def update(self, keys, world, layers):
        # 1. Jump input
        self.handle_jump_input(keys)

        # 2. Gravity
        self.apply_gravity(layers)

        # 3. Movement (allowed even while jumping)
        dx = dy = 0
        if keys[pygame.K_a]: dx -= self.speed
        if keys[pygame.K_d]: dx += self.speed
        if keys[pygame.K_w]: dy -= self.speed
        if keys[pygame.K_s]: dy += self.speed

        # 4. Move world + player axis-by-axis
        self.try_move(dx, 0, world, layers)
        self.try_move(0, dy, world, layers)

        # 5. Update hitbox
        self.update_hitbox()
