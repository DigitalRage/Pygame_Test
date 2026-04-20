class World:
    def __init__(self, layers):
        # List of GroundLayer objects
        self.layers = layers

    def scroll(self, dx, dy):
        # Scroll all layers together
        for layer in self.layers:
            layer.scroll(dx, dy)
