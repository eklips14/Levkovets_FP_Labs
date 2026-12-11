"""pytest-тести ЛР8, варіант 5: команди графічного редактора."""

from dataclasses import FrozenInstanceError, dataclass

import pytest

from evaluator import (
    EditorError,
    add_shape,
    count_commands,
    depth,
    execute,
    find,
    flatten,
    kind,
    make_command,
    run_script,
    stats,
    trace,
)
from model import Command, Delete, Group, Move, Primitive, Rotate, Scale, Scene, Shape
from pretty import pretty, render, render_shape, tree

LOGO = Shape("logo", x=1, y=2)
SCENE = Scene((LOGO, Shape("frame")))


@pytest.mark.parametrize(
    ("command", "expected_kind", "text", "shape"),
    [
        (Move("logo", 3, -2), "move", "move(logo, 3, -2)", Shape("logo", 4, 0)),
        (Rotate("logo", 45), "rotate", "rotate(logo, 45°)", Shape("logo", 1, 2, 45)),
        (Scale("logo", 1.5), "scale", "scale(logo, x1.5)", Shape("logo", 1, 2, 0, 1.5)),
        (Delete("logo"), "delete", "delete(logo)", None),
    ],
)
def test_each_variant(
    command: Primitive, expected_kind: str, text: str, shape: Shape | None
) -> None:
    """Тест: кожен варіант ADT має свій kind, рендер і результат виконання."""
    assert kind(command) == expected_kind
    assert render(command) == text
    assert count_commands(command) == 1
    result = execute(SCENE, command)
    assert find(result, "logo") == shape
    assert find(result, "frame") == Shape("frame")


def test_make_command_from_literal() -> None:
    """Тест: побудова команд за назвою Literal."""
    assert make_command("move", "a", 1, 2) == Move("a", 1, 2)
    assert make_command("rotate", "a", 30) == Rotate("a", 30)
    assert make_command("scale", "a", 2) == Scale("a", 2)
    assert make_command("delete", "a") == Delete("a")
    with pytest.raises(EditorError):
        make_command("move", "a", 1)


def test_nested_group_script() -> None:
    """Тест: вкладені групи команд виконуються послідовно над кількома фігурами."""
    script = Group(
        (
            Move("logo", 10, 0),
            Group(
                (Rotate("logo", 300), Group((Rotate("logo", 90), Scale("frame", 3))))
            ),
            Delete("frame"),
        )
    )
    result = execute(SCENE, script)
    assert result == Scene((Shape("logo", 11, 2, 30),))
    assert count_commands(script) == 8
    assert depth(script) == 4
    assert stats([script]) == {"move": 1, "rotate": 2, "scale": 1, "delete": 1}
    assert len(flatten(script)) == 5


def test_run_script_and_trace() -> None:
    """Тест: run_script через reduce і історія станів через accumulate."""
    commands: list[Command] = [Move("logo", 1, 1), Scale("logo", 2), Delete("frame")]
    history = trace(SCENE, commands)
    assert len(history) == 4
    assert history[0] == SCENE
    assert history[-1] == run_script(SCENE, commands)
    assert history[-1] == Scene((Shape("logo", 2, 3, 0, 2),))
    assert run_script(SCENE, []) == SCENE
    assert execute(SCENE, Group()) == SCENE


def test_state_is_not_mutated() -> None:
    """Тест: команди повертають новий стан і не змінюють старий."""
    before = Scene((Shape("logo", 1, 2), Shape("frame")))
    run_script(before, [Move("logo", 5, 5), Delete("frame")])
    assert before == SCENE
    assert add_shape(SCENE, Shape("text")) != SCENE
    assert len(SCENE.shapes) == 2


def test_nodes_are_immutable() -> None:
    """Тест: вузли frozen і хешовані."""
    command = Move("logo", 1, 1)
    with pytest.raises(FrozenInstanceError):
        command.dx = 5  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        LOGO.x = 0  # type: ignore[misc]
    assert len({Delete("a"), Delete("a"), Rotate("a", 1)}) == 2


def test_rotation_is_normalized() -> None:
    """Тест: кут повороту приводиться до діапазону [0, 360)."""
    scene = run_script(SCENE, [Rotate("logo", 350), Rotate("logo", 20)])
    assert find(scene, "logo") == Shape("logo", 1, 2, 10)
    scene = execute(SCENE, Rotate("logo", -90))
    assert find(scene, "logo") == Shape("logo", 1, 2, 270)


def test_protocol_support() -> None:
    """Тест: будь-який об'єкт з to_commands() підходить під SupportsCommands."""

    @dataclass(frozen=True)
    class Shift:
        """Макрос зсуву по діагоналі."""

        target: str
        times: int

        def to_commands(self) -> tuple[Command, ...]:
            """Послідовність однакових зсувів."""
            return tuple(Move(self.target, 1, 1) for _ in range(self.times))

    result = run_script(SCENE, [Shift("logo", 3), Scale("logo", 2)])
    assert find(result, "logo") == Shape("logo", 4, 5, 0, 2)
    assert flatten(Shift("logo", 2)) == (Move("logo", 1, 1), Move("logo", 1, 1))


def test_errors() -> None:
    """Тест: команда над видаленою фігурою, нульовий і від'ємний масштаб."""
    deleted = execute(SCENE, Delete("frame"))
    with pytest.raises(EditorError, match="frame"):
        execute(deleted, Move("frame", 1, 1))
    with pytest.raises(EditorError):
        execute(deleted, Delete("frame"))
    with pytest.raises(EditorError):
        execute(SCENE, Scale("logo", 0))
    with pytest.raises(EditorError):
        execute(SCENE, Scale("logo", -2))
    with pytest.raises(EditorError):
        add_shape(SCENE, Shape("logo"))


def test_failed_group_keeps_state() -> None:
    """Тест: помилка у вкладеній групі не змінює вихідний стан."""
    script = Group((Move("logo", 5, 5), Group((Delete("logo"), Rotate("logo", 10)))))
    with pytest.raises(EditorError):
        execute(SCENE, script)
    assert find(SCENE, "logo") == LOGO


def test_pretty_and_tree_view() -> None:
    """Тест: текстове представлення сцени і дерева команд."""
    assert render_shape(LOGO) == "logo: pos=(1, 2), angle=0°, scale=x1"
    assert pretty(Scene()) == "scene[0]: порожньо"
    assert pretty(Scene((LOGO,))) == "scene[1]\n  logo: pos=(1, 2), angle=0°, scale=x1"
    script = Group((Delete("a"), Group((Scale("b", 2),))))
    assert render(script) == "group[delete(a), group[scale(b, x2)]]"
    assert tree(script) == (
        "script: group[2]\n  [0]: delete(a)\n  [1]: group[1]\n    [0]: scale(b, x2)"
    )
