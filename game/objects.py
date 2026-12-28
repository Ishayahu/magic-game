class GameObject:
    pass


class Mage(GameObject):
    def __init__(
        self,
        health=100,
        max_energy=300,
        max_input=50,
        max_output=100,
    ):
        self.health = health
        self.energy = max_energy
        self.max_energy = max_energy
        self.max_input = max_input
        self.max_output = max_output


class Transformer(GameObject):
    def __init__(self, capacity=100):
        self.capacity = capacity
        self.consumers = []
