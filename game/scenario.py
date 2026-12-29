from .objects import Generator, Mage, Transformer
from .world import World


def create_world():
    # Конкретная тестовая конфигурация отделена от движка,
    # чтобы можно было повторять эксперименты и сбрасывать мир.
    world = World()

    generator = Generator(capacity=1000)
    transformer = Transformer(capacity=100)
    player = Mage()
    opponent = Mage()

    generator.connect(transformer)
    transformer.connect(player)
    transformer.connect(opponent)

    world.objects.extend([generator, transformer, player, opponent])

    # Ссылки нужны отладочному интерфейсу, а не игровой логике.
    return world, player, opponent
