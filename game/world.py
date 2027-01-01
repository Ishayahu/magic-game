class World:
    def __init__(self):
        self.objects = []
        self.events = []
        # Начальные экспериментальные тарифы мира; баланс пока не настроен.
        self.memory_energy_cost = 0.001
        self.instruction_energy_cost = 1

    def get_visible_objects(self, player_id):
        # В прототипе видимость не ограничена; интерфейс не зависит от этого правила.
        return self.objects

    def get_object(self, object_id):
        for obj in self.objects:
            if obj.get_id() == object_id:
                return obj
        return None

    def remove_object(self, obj):
        # Удаляем штатные энергетические связи, чтобы исчезнувшая
        # сущность не продолжала получать энергию из сети.
        self.objects.remove(obj)
        for source in self.objects:
            source.consumers[:] = [consumer for consumer in source.consumers
                                   if consumer is not obj]
        obj.consumers.clear()

    def process_events(self):
        for event in self.events:
            pass  # Формат событий пока не определён.
        self.events.clear()

    def next_tick(self):
        self.process_events()
        # Стабильная сортировка сохраняет исходный порядок при равных
        # приоритетах. Не меняем сам список и учитываем изменения каждый такт.
        for obj in sorted(self.objects, key=lambda obj: obj.priority, reverse=True):
            if obj in self.objects:
                obj.update(self)

        # Оплата существования глобальна: даже поздний источник энергии
        # должен успеть передать ресурс до проверки выживания сущности.
        for obj in list(self.objects):
            if obj in self.objects:
                obj.end_tick(self)
