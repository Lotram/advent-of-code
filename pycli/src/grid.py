from collections.abc import Collection, Iterator, Mapping
from enum import Enum
from typing import IO, Any, ClassVar, NamedTuple, Self

import numpy as np
import rich
from numpy.typing import ArrayLike, DTypeLike, NDArray
from rich.table import Table
from rich.text import Text


class VectorMixin:
    _fields: ClassVar[tuple[str, ...]]

    @property
    def fields(self) -> tuple[str, ...]:
        return self._fields

    def __add__(self, vec: Self) -> Self:
        kwargs = {
            field: getattr(self, field) + getattr(vec, field) for field in self.fields
        }
        return self.__class__(**kwargs)

    def __sub__(self, other: Self) -> Self:
        return self.__add__(-other)

    def __neg__(self) -> Self:
        return self * -1

    def __mul__(self, value: int) -> Self:
        kwargs = {field: getattr(self, field) * value for field in self.fields}
        return self.__class__(**kwargs)

    def __rmul__(self, value: int) -> Self:
        return self.__mul__(value)

    def __floordiv__(self, value: int) -> Self:
        kwargs = {field: getattr(self, field) // value for field in self.fields}
        return self.__class__(**kwargs)

    def norm(self, p: int = 1) -> float:
        return pow(sum(pow(abs(x), p) for x in self), 1 / p)

    def __iter__(self) -> Iterator[int]:
        for field in self.fields:
            yield getattr(self, field)


class _Vector2D(NamedTuple):
    x: int
    y: int


class Vector2D(VectorMixin, _Vector2D):  # ty: ignore[incompatible-method-override]
    def rotate(self, k: int) -> Self:
        """
        rotate by 90 degres, clockwise
        """
        match k % 4:
            case 0:
                values = (self[0], self[1])
            case 1:
                values = (self[1], -self[0])
            case 2:
                values = (-self[0], -self[1])
            case _:
                values = (-self[1], self[0])
        return self.__class__(*values)


class Particle2D(NamedTuple):
    position: Vector2D
    speed: Vector2D
    acceleration: Vector2D

    def get_position(self, t: int) -> Vector2D:
        return self.position + t * self.speed + t * (t + 1) // 2 * self.acceleration

    def get_speed(self, t: int) -> Vector2D:
        return self.speed + t * self.acceleration


class _Vector3D(NamedTuple):
    x: int
    y: int
    z: int


class Vector3D(VectorMixin, _Vector3D):  # ty: ignore[incompatible-method-override]
    pass


# FIXME: legacy, should be removed
class _Vector(NamedTuple):
    row: int
    col: int


class Vector(VectorMixin, _Vector):  # ty: ignore[incompatible-method-override]
    def rotate(self, k: int) -> Self:
        """
        rotate by 90 degres, clockwise
        """
        match k % 4:
            case 0:
                values = (self[0], self[1])
            case 1:
                values = (self[1], -self[0])
            case 2:
                values = (-self[0], -self[1])
            case _:
                values = (-self[1], self[0])
        return self.__class__(*values)


class Direction(Vector, Enum):
    NORTH = (-1, 0)
    EAST = (0, 1)
    SOUTH = (1, 0)
    WEST = (0, -1)

    def __add__(self, vec: Vector) -> Vector:  # ty: ignore[incompatible-method-override]
        return Vector(*self) + vec

    def __sub__(self, other: Vector) -> Vector:  # ty: ignore[incompatible-method-override]
        return Vector(*self) - other

    def __mul__(self, value: int) -> Vector:  # ty: ignore[incompatible-method-override]
        return Vector(*self) * value

    def __rmul__(self, value: int) -> Vector:  # ty: ignore[incompatible-method-override]
        return self * value

    def __floordiv__(self, value: int) -> Vector:  # ty: ignore[incompatible-method-override]
        return Vector(*self) // value

    def __neg__(self) -> "Direction":
        return self.rotate(2)

    def rotate(self, k: int) -> "Direction":
        """
        rotate by 90 degres, clockwise
        """
        return Direction(Vector(*self).rotate(k))

    def __repr__(self) -> str:
        return self.name

    __str__ = __repr__


NORTH = Direction.NORTH
EAST = Direction.EAST
SOUTH = Direction.SOUTH
WEST = Direction.WEST

DIRECTIONS: list[Direction] = list(Direction)
DIAG_DIRECTIONS: list[Vector] = [
    Vector(-1, -1),
    Vector(1, -1),
    Vector(1, 1),
    Vector(-1, 1),
]


# TODO: make this work with 3D ?
# TODO: make this work with (x, y) instead of (row, col) ?
class Grid:
    def __init__(self, arr: ArrayLike, diag: bool = False) -> None:
        self.arr: NDArray[Any] = np.array(arr)
        self.diag = diag

    @classmethod
    def from_text(
        cls,
        text: str,
        diag: bool = False,
        dtype: DTypeLike | None = None,
        *,
        truthy_value: Any = None,
    ) -> Self:
        array = np.array(list(map(list, text.strip().split("\n"))), dtype=dtype)
        if truthy_value is not None:
            array = array == truthy_value

        return cls(array, diag=diag)

    @classmethod
    def from_complex_values(
        cls,
        values: Collection[complex],
        default: Any = False,
        value: Any = True,
        dtype: DTypeLike = bool,
    ) -> Self:
        min_col = int(min(c.real for c in values))
        max_col = int(max(c.real for c in values))
        max_row = int(max(c.imag for c in values))
        min_row = int(min(c.imag for c in values))
        row_size = max_row - min_row + 1
        col_size = max_col - min_col + 1
        array = np.full((row_size, col_size), default, dtype=dtype)
        for val in values:
            array[max_row - int(val.imag)][int(val.real - min_col)] = value

        return cls(array)

    def __getitem__(self, item: Any) -> Any:
        return self.arr.__getitem__(item)

    def __setitem__(self, item: Any, value: Any) -> None:
        self.arr.__setitem__(item, value)

    @property
    def row_size(self) -> int:
        return len(self.arr)

    @property
    def col_size(self) -> int:
        return len(self.arr[0])

    def __contains__(self, vector: Vector) -> bool:
        return 0 <= vector[0] < self.row_size and 0 <= vector.col < self.col_size

    def contains(self, vector: Vector) -> bool:
        return vector in self

    def neighbours(self, vector: Vector) -> Iterator[tuple[Vector, Any]]:
        directions = DIRECTIONS + DIAG_DIRECTIONS if self.diag else DIRECTIONS
        for direction in directions:
            neighbour = vector + direction
            if self.contains(neighbour):
                yield (neighbour, self[neighbour])

    @property
    def rows(self) -> Iterator[NDArray[Any]]:
        yield from self.arr

    def get_row(self, idx: int) -> NDArray[Any]:
        return self.arr[idx]

    def get(self, vector: Vector, default: Any = None) -> Any:
        if vector not in self:
            return default
        return self[vector]

    @property
    def columns(self) -> Iterator[NDArray[Any]]:
        yield from self.arr.transpose()

    def get_col(self, idx: int) -> NDArray[Any]:
        return self.arr[:, idx]

    def flat_iter(self) -> Iterator[tuple[Vector, Any]]:
        yield from (
            (Vector(row_idx, col_idx), val)
            for row_idx, row in enumerate(self.rows)
            for col_idx, val in enumerate(row)
        )

    def find_iter(self, value: Any) -> Iterator[Vector]:
        for row, col in zip(*np.where(self.arr == value), strict=False):
            yield Vector(int(row), int(col))

    def find(self, value: Any) -> Vector:
        return next(self.find_iter(value))

    def find_all(self, value: Any) -> list[Vector]:
        return list(self.find_iter(value))

    def replace(self, old: Any, new: Any) -> None:
        self.arr[self.arr == old] = new

    def rot90(self, k: int) -> None:
        self.arr = np.rot90(self.arr, k)

    def to_string(self) -> str:
        if self.arr.dtype == "bool":
            ## FIXME we should explicitly set the truthy value, as it's sometimes '#', sometimes '.'
            rows = iter(np.where(self.arr, "#", "."))
            # rows = self.rows
        else:
            rows = self.rows

        return "\n".join(("".join(map(str, row))) for row in rows)

    def print(
        self,
        file: IO[str] | None = None,
        color_rules: Mapping[str, str] | None = None,
    ) -> None:
        if color_rules is not None:
            text = self.to_string()
            result = []

            for char in text:
                if char in color_rules:
                    color = color_rules[char]
                    result.append(f"[{color}]{char}[/{color}]")
                else:
                    result.append(char)
            rich.print("".join(result))

        else:
            rich.print(self)

    # Unused for now
    def _to_rich_table(self) -> Table:
        table = Table(show_lines=False, show_edge=False, box=None, padding=0)
        for row in self.to_string().splitlines():
            table.add_row(*list(row))

        return table

    def __rich__(self) -> Text:
        return Text(self.to_string())

    def transpose(self) -> "Grid":
        return Grid(self.arr.transpose(), self.diag)


def complex_from_positions(row_idx: int, col_idx: int, row_count: int) -> complex:
    return col_idx + (row_count - row_idx - 1) * 1j
