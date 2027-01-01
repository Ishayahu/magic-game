import sys

from .executor import execute


class GameObject:
    # Обычные объекты обновляются до энергетической сети (приоритеты 1–10).
    # Приоритет не защищён: магия может менять порядок обновления.
    def __init__(self, max_energy=0, max_input=0, max_output=0, priority=100):
        self.priority = priority
        self.energy = 0
        self.max_energy = max_energy
        # Лимит на одно подключение, а не на сумму поступлений за такт:
        # несколько источников позволяют ускорить восстановление.
        self.max_input = max_input
        self.max_output = max_output
        # Единственный источник истины о подключениях — список поставщика.
        # Любой объект может отдавать энергию, в том числе маг.
        self.consumers = []

    def get_id(self):
        # Инкапсулируем идентификацию: постоянные ID пока не нужны.
        return id(self)

    def connect(self, consumer):
        """Штатное подключение; прямое изменение consumers остаётся возможным."""
        self.consumers.append(consumer)
        if isinstance(consumer, Transformer):
            consumer.priority = self.priority - 1
        # Генератор тоже подключаем: исходная конфигурация не является запретом.

    def distribute_energy(self):
        if not self.consumers:
            return

        available = min(self.energy, self.max_output)
        # Доли фиксируются до передачи; невостребованные доли не перераспределяем.
        share = available / len(self.consumers)

        for consumer in self.consumers:
            amount = max(0, min(
                share,
                consumer.max_input,
                consumer.max_energy - consumer.energy,
            ))
            consumer.energy += amount
            self.energy -= amount

    def update(self, world):
        self.distribute_energy()


    def end_tick(self, world):
        """Завершение такта после работы и распределения энергии всех объектов."""
        pass


class MagicalEntity(GameObject):
    def __init__(self, max_energy=float("inf"), max_input=float("inf"),
                 max_output=float("inf"), priority=100):
        super().__init__(max_energy, max_input, max_output, priority)

    def get_memory_size(self):
        """Приблизительный размер собственных данных, без обхода других игровых объектов."""
        seen = {id(self)}

        def size(value):
            if isinstance(value, GameObject) or id(value) in seen:
                return 0
            seen.add(id(value))
            result = sys.getsizeof(value)
            if isinstance(value, dict):
                result += sum(size(k) + size(v) for k, v in value.items())
            elif isinstance(value, (list, tuple, set, frozenset)):
                result += sum(size(item) for item in value)
            return result

        return sys.getsizeof(self) + size(vars(self))

    def end_tick(self, world):
        # Сначала сущность выполняет работу и может получить или передать
        # энергию. Существование оплачивается только после общего обновления.
        cost = self.get_memory_size() * world.memory_energy_cost
        if self.energy < cost:
            self.energy = 0
            world.remove_object(self)
        else:
            self.energy -= cost


class Spell(MagicalEntity):
    def __init__(self, code, caster, persistent=False):
        super().__init__(priority=caster.priority - 1)
        # Авторство не определяет источник питания и может быть изменено.
        self.code = code
        self.caster = caster
        self.persistent = persistent
        self.executed = False

    def update(self, world):
        # Заклинание расходует собственный запас, а не энергию автора.
        # Пока отдельный бюджет не задан, доступны весь запас и max_output.
        if self.persistent or not self.executed:
            execute(self.code, self, world, self.energy)
            self.executed = True
        super().update(world)

    def end_tick(self, world):
        super().end_tick(world)
        # Одноразовое заклинание завершает жизненный цикл после попытки
        # исполнения; постоянное зависит только от оплаты существования.
        if not self.persistent and self.executed and self in world.objects:
            world.remove_object(self)


class Mage(GameObject):
    def __init__(self, health=100, max_energy=300, max_input=50, max_output=100):
        super().__init__(max_energy, max_input, max_output)
        self.health = health
        self.energy = max_energy


class Transformer(GameObject):
    def __init__(self, capacity=100, priority=9):
        super().__init__(capacity, capacity, capacity, priority=priority)

    def update(self, world):
        self.distribute_energy()
        # По умолчанию это временный буфер, а не накопитель.
        # Игрок может изменить поведение и сохранять остаток.
        self.energy = 0


class Generator(Transformer):
    def __init__(self, capacity=100, priority=10):
        super().__init__(capacity=capacity, priority=priority)

    def update(self, world):
        # Первичный ресурс мира неисчерпаем; генератор отличается
        # от трансформатора только восполнением перед распределением.
        self.energy = self.max_energy
        super().update(world)
