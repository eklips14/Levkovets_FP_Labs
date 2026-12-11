"""Чисті операції над командами редактора через match/case (ЛР8, варіант 5)."""

from collections import Counter
from collections.abc import Iterable
from dataclasses import replace
from functools import reduce
from itertools import accumulate
from typing import assert_never

from model import (
    Command,
    CommandName,
    Delete,
    Group,
    Move,
    Primitive,
    Rotate,
    Scale,
    Scene,
    Shape,
    SupportsCommands,
)


class EditorError(ValueError):
    """Некоректна команда: відсутня фігура або неприпустимий масштаб."""


def kind(command: Primitive) -> CommandName:
    """Назва елементарної команди як Literal."""
    match command:
        case Move():
            return "move"
        case Rotate():
            return "rotate"
        case Scale():
            return "scale"
        case Delete():
            return "delete"
        case _:
            assert_never(command)


def make_command(name: CommandName, target: str, *args: float) -> Primitive:
    """Будує команду за назвою з Literal та числовими аргументами."""
    match name, args:
        case "move", (dx, dy):
            return Move(target, dx, dy)
        case "rotate", (degrees,):
            return Rotate(target, degrees)
        case "scale", (factor,):
            return Scale(target, factor)
        case "delete", ():
            return Delete(target)
        case _:
            raise EditorError(f"Неправильні аргументи для '{name}': {args!r}")


def flatten(command: Command | SupportsCommands) -> tuple[Primitive, ...]:
    """Розгортає вкладені групи та макроси в плоску послідовність команд."""
    match command:
        case Group(commands=commands):
            return tuple(p for c in commands for p in flatten(c))
        case Move() | Rotate() | Scale() | Delete():
            return (command,)
        case SupportsCommands():
            return flatten(Group(command.to_commands()))
        case _:
            assert_never(command)


def count_commands(command: Command) -> int:
    """Кількість вузлів дерева команд, включно з групами (рекурсивно)."""
    match command:
        case Group(commands=commands):
            return 1 + sum(count_commands(c) for c in commands)
        case _:
            return 1


def depth(command: Command) -> int:
    """Глибина вкладеності: елементарна команда має глибину 1."""
    match command:
        case Group(commands=commands):
            return 1 + max((depth(c) for c in commands), default=0)
        case _:
            return 1


def stats(commands: Iterable[Command]) -> dict[CommandName, int]:
    """Кількість елементарних команд кожного типу з урахуванням вкладених груп."""
    counts = reduce(
        lambda acc, c: acc + Counter(map(kind, flatten(c))),
        commands,
        Counter[CommandName](),
    )
    return dict(counts)


def find(scene: Scene, name: str) -> Shape | None:
    """Фігура за назвою або None."""
    return next((s for s in scene.shapes if s.name == name), None)


def _require(scene: Scene, name: str) -> Shape:
    """Фігура за назвою; відсутня або видалена фігура - помилка."""
    shape = find(scene, name)
    if shape is None:
        raise EditorError(f"Фігуру '{name}' не знайдено (видалена або не існує)")
    return shape


def add_shape(scene: Scene, shape: Shape) -> Scene:
    """Повертає НОВУ сцену з доданою фігурою; назви мають бути унікальні."""
    if find(scene, shape.name) is not None:
        raise EditorError(f"Фігура '{shape.name}' вже існує")
    return Scene((*scene.shapes, shape))


def transform(shape: Shape, command: Move | Rotate | Scale) -> Shape:
    """Повертає НОВУ фігуру після переміщення, повороту або масштабування."""
    match command:
        case Move(dx=dx, dy=dy):
            return replace(shape, x=shape.x + dx, y=shape.y + dy)
        case Rotate(degrees=degrees):
            return replace(shape, angle=(shape.angle + degrees) % 360)
        case Scale(factor=factor) if factor > 0:
            return replace(shape, scale=shape.scale * factor)
        case Scale(factor=factor):
            raise EditorError(f"Масштаб має бути додатним, отримано {factor}")
        case _:
            assert_never(command)


def execute(scene: Scene, command: Command) -> Scene:
    """Чисто застосовує одну команду до сцени і повертає НОВИЙ стан."""
    match command:
        case Move() | Rotate() | Scale():
            updated = transform(_require(scene, command.target), command)
            return Scene(
                tuple(updated if s.name == updated.name else s for s in scene.shapes)
            )
        case Delete(target=target):
            _require(scene, target)
            return Scene(tuple(s for s in scene.shapes if s.name != target))
        case Group(commands=commands):
            return run_script(scene, commands)
        case _:
            assert_never(command)


def run_script(scene: Scene, commands: Iterable[Command | SupportsCommands]) -> Scene:
    """Виконує послідовність команд і макросів через reduce."""
    return reduce(execute, (p for c in commands for p in flatten(c)), scene)


def trace(scene: Scene, commands: Iterable[Command]) -> list[Scene]:
    """Історія станів: початковий стан і стан після кожної команди."""
    return list(accumulate(commands, execute, initial=scene))
