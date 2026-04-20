import pygame
from collision import check_collision, get_support_layer, foot_collision

class Character(pygame.sprite.Sprite):
    def __init__(self, image_path, x, y):
        super().__init__()
        self.image = pygame.image.load(image_path).convert_alpha()
        self.rect = self.image.get_rect(center=(400, 300))

        self.world_x = x
        self.world_y = y

        # FEET: Narrower than body to ensure smooth falling
        self.hitbox = pygame.Rect(0, 0, 16, 4)

        # BODY: Used only for hitting walls that are HIGHER than us
        self.body_rect = pygame.Rect(0, 0, 24, 24)
        self.body_mask = pygame.Mask(self.body_rect.size, fill=True)
        
        self.z = 0
        self.jump_power = 12
        self.vertical_speed = 0
        self.gravity = 1
        self.is_jumping = False
        self.jump_pressed = False
        self.speed = 5
        self.update_hitbox()

    def update_hitbox(self):
        self.hitbox.centerx = self.rect.centerx
        self.hitbox.bottom = self.rect.bottom
        self.body_rect.centerx = self.rect.centerx
        self.body_rect.bottom = self.rect.bottom - 2

    def find_landing_layer(self, layers, old_z):
        candidates = [l for l in layers if foot_collision(self, l) and l.z < old_z and l.z >= self.z]
        return max(candidates, key=lambda l: l.z) if candidates else None

    def apply_gravity(self, layers):
        support = get_support_layer(self, layers)

        if not self.is_jumping and self.z > 0 and support is None:
            self.is_jumping = True
            self.vertical_speed = -2

        if self.is_jumping:
            old_z = self.z
            self.z += self.vertical_speed
            self.vertical_speed -= self.gravity

            if self.vertical_speed < 0:
                landing = self.find_landing_layer(layers, old_z)
                if landing:
                    self.z = landing.z
                    self.is_jumping = False
                    self.vertical_speed = 0
                    return

            if self.z <= 0:
                self.z = 0
                self.is_jumping = False
                self.vertical_speed = 0

    def try_move(self, dx, dy, world, layers):
        if dx == 0 and dy == 0: return
        
        old_pos = [(l.rect.x, l.rect.y) for l in world.layers]
        old_world_x, old_world_y = self.world_x, self.world_y
        
        # We don't even need old_body_rect anymore because our current Z-layer 
        # is no longer treated as a wall.
        world.scroll(-dx, -dy)
        self.world_x += dx
        self.world_y += dy
        self.update_hitbox()

        if check_collision(self, layers):
            for l, (ox, oy) in zip(world.layers, old_pos):
                l.rect.x, l.rect.y = ox, oy
            self.world_x, self.world_y = old_world_x, old_world_y
            self.update_hitbox()

    def update(self, keys, world, layers):
        if keys[pygame.K_SPACE] and not self.jump_pressed:
            if not self.is_jumping:
                self.is_jumping = True
                self.vertical_speed = self.jump_power
            self.jump_pressed = True
        if not keys[pygame.K_SPACE]: self.jump_pressed = False

        self.apply_gravity(layers)

        dx = (keys[pygame.K_d] - keys[pygame.K_a]) * self.speed
        dy = (keys[pygame.K_s] - keys[pygame.K_w]) * self.speed

        self.try_move(dx, 0, world, layers)
        self.try_move(0, dy, world, layers)