import pygame
from collision import check_collision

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

        # Body hitbox used for movement collision
        hitbox_width = max(10, self.rect.width // 3)
        hitbox_height = max(10, self.rect.height // 3)
        self.hitbox = pygame.Rect(0, 0, hitbox_width, hitbox_height)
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
        # Hitbox follows the player body center, slightly above the ground
        self.hitbox.centerx = self.rect.centerx
        self.hitbox.bottom = self.rect.bottom - 5  # 5 pixels above the sprite bottom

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

    def apply_gravity(self):
        if self.is_jumping:
            self.z += self.vertical_speed
            self.vertical_speed -= self.gravity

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

        # Save layer positions in case this axis move is blocked
        old_positions = [(layer.rect.x, layer.rect.y) for layer in world.layers]
        old_world_x = self.world_x
        old_world_y = self.world_y

        self.move(dx, dy, world)
        self.update_hitbox()

        if check_collision(self, layers):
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
        self.apply_gravity()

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
