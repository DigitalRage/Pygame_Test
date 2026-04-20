class World:
    def __init__(self, layers):
        self.layers = layers
    def scroll(self, dx, dy):
        for layer in self.layers:
            layer.scroll(dx, dy)