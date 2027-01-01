import sys
import math


class EnergyExhausted(BaseException):
    """Внутренний сигнал остановки вычислений при исчерпании бюджета."""


def execute(code, actor, world, budget):
    """Исполняет доверенный код за счёт энергии actor.

    Исполнитель не определяет судьбу объекта: это задача конца такта.
    При аварии остаток зарезервированной энергии рассеивается.

    ```mermaid
    flowchart TD
        A[Проверить и зарезервировать бюджет] --> B[Установить трассировщик]
        B --> C{Следующая инструкция}
        C -->|Достаточно энергии| D[Списать стоимость]
        D --> E[Выполнить инструкцию]
        E --> C
        C -->|Бюджет исчерпан| F[Прервать исполнение]
        E -->|Необработанное исключение| F
        C -->|Нормальное завершение| G[Вернуть остаток]
        F --> H[Восстановить трассировщик]
        G --> H
    ```

    sys.settrace не является песочницей и не ограничивает работу
    нативных функций. Только для доверенного экспериментального кода.
    """
    cost = world.instruction_energy_cost
    if not math.isfinite(cost) or cost <= 0:
        raise ValueError("Invalid instruction energy cost")
    if not math.isfinite(budget) or budget < 0:
        raise ValueError("Invalid energy budget")

    remaining = max(0, min(budget, actor.energy, actor.max_output))
    actor.energy -= remaining
    previous_trace = sys.gettrace()

    def trace(frame, event, arg):
        nonlocal remaining
        if event == "call":
            frame.f_trace_opcodes = True
            frame.f_trace_lines = False
        elif event == "opcode":
            if remaining < cost:
                raise EnergyExhausted()
            remaining -= cost
        return trace

    try:
        compiled = compile(code, "<spell>", "exec")
        namespace = {"actor": actor, "world": world}
        sys.settrace(trace)
        exec(compiled, namespace)
    except (EnergyExhausted, Exception):
        # Частичные изменения сохраняются, остаток бюджета теряется.
        pass
    else:
        actor.energy += remaining
    finally:
        sys.settrace(previous_trace)
