"""Click through a whole test game without a display: march, rest, and hexes that can't be reached."""
from pathlib import Path

import pygame
from rlc import compile, generate_module, stdlib_file
from rlc.pygame_ui import Context, Pictures, Theme, dispatch, draw, window_size

src = Path(__file__).resolve().parents[1] / "src"
ui = str(src / "ui.rl")
entry = stdlib_file("ui/pygame_entry.rl")
root = generate_module("panel", [ui, entry], "emit_ui", rlc_includes=[str(src)]).build()
pygame.font.init()
ctx = Context(Theme(), pictures=Pictures(str(src.parent / "images")))

with compile([ui], rlc_includes=[str(src)]) as program:
    state = program.start()

    def show():
        surface = pygame.Surface(window_size(root, state.state, ctx))
        draw(surface, root, state.state, ctx, state)
        return surface

    def click(pos):
        return dispatch(ctx, state, pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))

    def targets():
        """The spots on the map and the buttons under it."""
        surface = show()
        spots = [t.rect.center for t in ctx.targets if t.rect.centery < 990]
        return surface, spots, [t.rect.center for t in ctx.targets if t.rect.centery >= 990]

    build = src.parent / "build"
    surface, spots, buttons = targets()
    assert not spots and len(buttons) == 2, "Three or four players"
    assert click(buttons[1])
    assert state.state.players.value == 4 and state.state.acting == 0

    surface, spots, buttons = targets()
    pygame.image.save(surface, str(build / "board.png"))
    assert len(spots) == 6 and len(buttons) == 1, "Open land on six sides of the Mongols"
    before = state.state.armies[0].value
    east = max(spots)
    assert not click((east[0] + 200, east[1])), "Too far"
    assert state.state.armies[0].value == before
    assert click(east)
    assert state.state.armies[0].value == before + 1, "The hex to the east"
    assert state.state.acting == 1

    moves = 1
    while not state.is_done():
        _, spots, buttons = targets()
        assert click(min(spots) if moves % 3 else buttons[0])
        moves += 1
    assert moves == 40
    surface, spots, buttons = targets()
    pygame.image.save(surface, str(build / "end.png"))
    assert not spots and not buttons, "Nothing to click at the end"
print("clicks: a whole game of 40 moves")
