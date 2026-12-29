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

    def update(self):
        self.distribute_energy()


class Mage(GameObject):
    def __init__(self, health=100, max_energy=300, max_input=50, max_output=100):
        super().__init__(max_energy, max_input, max_output)
        self.health = health
        self.energy = max_energy


class Transformer(GameObject):
    def __init__(self, capacity=100, priority=9):
        super().__init__(capacity, capacity, capacity, priority=priority)

    def update(self):
        self.distribute_energy()
        # По умолчанию это временный буфер, а не накопитель.
        # Игрок может изменить поведение и сохранять остаток.
        self.energy = 0


class Generator(Transformer):
    def __init__(self, capacity=100, priority=10):
        super().__init__(capacity=capacity, priority=priority)

    def update(self):
        # Первичный ресурс мира неисчерпаем; генератор отличается
        # от трансформатора только восполнением перед распределением.
        self.energy = self.max_energy
        super().update()
