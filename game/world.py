class World:
    def __init__(self):
        self.objects = []
        self.events = []

    def process_events(self):
        for event in self.events:
            pass  # Формат событий пока не определён.
        self.events.clear()

    def next_tick(self):
        self.process_events()
        # Стабильная сортировка сохраняет исходный порядок при равных
        # приоритетах. Не меняем сам список и учитываем изменения каждый такт.
        for obj in sorted(self.objects, key=lambda obj: obj.priority, reverse=True):
            obj.update()
