from game.objects import GameObject


def serialize_value(value):
    # Ссылки сохраняют идентичность объектов и не разворачивают граф мира.
    if isinstance(value, GameObject):
        return value.get_id()

    if isinstance(value, (list, tuple)):
        return [serialize_value(item) for item in value]

    if isinstance(value, dict):
        return {key: serialize_value(item) for key, item in value.items()}

    return value


def serialize_object(obj):
    # Не фиксируем схему свойств: магия может добавлять новые атрибуты.
    return {
        "id": obj.get_id(),
        "type": type(obj).__name__,
        "properties": serialize_value(vars(obj)),
    }
