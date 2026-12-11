"""ADT команд графічного редактора (ЛР8, варіант 5).

Command = Move | Rotate | Scale | Delete | Group - сума варіантів, кожен вузол -
незмінний frozen dataclass. Group рекурсивний: містить tuple команд.
Стан редактора (Scene) і фігури (Shape) також незмінні.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol, runtime_checkable

CommandName = Literal["move", "rotate", "scale", "delete"]


@dataclass(frozen=True, slots=True)
class Shape:
    """Фігура на полотні: позиція, кут повороту в градусах і масштаб."""

    name: str
    x: float = 0.0
    y: float = 0.0
    angle: float = 0.0
    scale: float = 1.0


@dataclass(frozen=True, slots=True)
class Scene:
    """Стан редактора: незмінний tuple фігур зі збереженням порядку."""

    shapes: tuple[Shape, ...] = ()


@dataclass(frozen=True, slots=True)
class Move:
    """Зсув фігури на (dx, dy)."""

    target: str
    dx: float
    dy: float


@dataclass(frozen=True, slots=True)
class Rotate:
    """Поворот фігури на degrees градусів."""

    target: str
    degrees: float


@dataclass(frozen=True, slots=True)
class Scale:
    """Масштабування фігури в factor разів."""

    target: str
    factor: float


@dataclass(frozen=True, slots=True)
class Delete:
    """Видалення фігури зі сцени."""

    target: str


@dataclass(frozen=True, slots=True)
class Group:
    """Складена команда (макрос): незмінний tuple вкладених команд."""

    commands: tuple[Command, ...] = ()


type Primitive = Move | Rotate | Scale | Delete
type Command = Primitive | Group


@runtime_checkable
class SupportsCommands(Protocol):
    """Структурний контракт: будь-який об'єкт з методом to_commands()."""

    def to_commands(self) -> tuple[Command, ...]:
        """Повертає послідовність команд, що представляє об'єкт."""
        ...
