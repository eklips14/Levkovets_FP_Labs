"""Моделі ЛР7, варіант 5: нормалізований запис спортсмена та клас Athlete."""

from dataclasses import dataclass
from functools import total_ordering
from typing import TypedDict


class AthleteRecord(TypedDict):
    """Нормалізований запис спортсмена."""

    name: str
    country: str
    points: float
    penalties: float
    age: int
    final_points: float


@total_ordering
@dataclass(frozen=True, eq=False)
class Athlete:
    """Спортсмен із порядком за final_points, потім меншими penalties, потім name.

    Достатньо __eq__ та __lt__, решту порівнянь добудовує @total_ordering.
    """

    name: str
    country: str
    points: float
    penalties: float
    age: int
    final_points: float

    def _key(self) -> tuple[float, float, str]:
        """Ключ порівняння: менший штраф вважається кращим результатом."""
        return self.final_points, -self.penalties, self.name

    def __eq__(self, other: object) -> bool:
        """Рівність за ключем; для чужих типів - NotImplemented."""
        if not isinstance(other, Athlete):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other: object) -> bool:
        """Менше за ключем; для чужих типів - NotImplemented."""
        if not isinstance(other, Athlete):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self) -> int:
        """Хеш узгоджений з __eq__."""
        return hash(self._key())

    @classmethod
    def from_record(cls, record: AthleteRecord) -> "Athlete":
        """Створює Athlete з нормалізованого запису."""
        return cls(**record)
