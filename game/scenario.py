from .objects import Generator, Mage, Transformer
from .world import World


def create_world():
    # Мир существует независимо от подключённых игроков.
    world = World()
    generator = Generator(capacity=1000)
    transformer = Transformer(capacity=100)
    generator.connect(transformer)
    world.objects.extend([generator, transformer])
    return world


def create_player(world):
    player = Mage()
    world.objects.append(player)

    # Для прототипа выбираем первый обычный трансформатор.
    for obj in world.objects:
        if isinstance(obj, Transformer) and not isinstance(obj, Generator):
            obj.connect(player)
            break

    return player.get_id()
