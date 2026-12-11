"""Текстове представлення команд і стану редактора (ЛР8, варіант 5)."""

from typing import assert_never

from model import Command, Delete, Group, Move, Rotate, Scale, Scene, Shape


def num(value: float) -> str:
    """Компактний запис числа без зайвих нулів."""
    return f"{value:g}"


def render(command: Command) -> str:
    """Однорядковий запис команди."""
    match command:
        case Move(target=t, dx=dx, dy=dy):
            return f"move({t}, {num(dx)}, {num(dy)})"
        case Rotate(target=t, degrees=degrees):
            return f"rotate({t}, {num(degrees)}°)"
        case Scale(target=t, factor=factor):
            return f"scale({t}, x{num(factor)})"
        case Delete(target=t):
            return f"delete({t})"
        case Group(commands=commands):
            return "group[" + ", ".join(render(c) for c in commands) + "]"
        case _:
            assert_never(command)


def render_shape(shape: Shape) -> str:
    """Однорядковий опис фігури."""
    return (
        f"{shape.name}: pos=({num(shape.x)}, {num(shape.y)}), "
        f"angle={num(shape.angle)}°, scale=x{num(shape.scale)}"
    )


def pretty(scene: Scene) -> str:
    """Багаторядковий опис сцени, по одній фігурі в рядку."""
    match scene:
        case Scene(shapes=shapes) if shapes:
            rows = (f"  {render_shape(s)}" for s in shapes)
            return "\n".join((f"scene[{len(shapes)}]", *rows))
        case _:
            return "scene[0]: порожньо"


def tree(command: Command, label: str = "script", level: int = 0) -> str:
    """Структура дерева команд, по одному вузлу в рядку."""
    prefix = "  " * level
    match command:
        case Group(commands=commands):
            head = f"{prefix}{label}: group[{len(commands)}]"
            rows = (tree(c, f"[{i}]", level + 1) for i, c in enumerate(commands))
            return "\n".join((head, *rows))
        case _:
            return f"{prefix}{label}: {render(command)}"
