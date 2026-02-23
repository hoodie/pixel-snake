import random
import time

import board
import TM1637
from digitalio import DigitalInOut, Direction
from neopixel import NeoPixel

# Hardware setup
display = TM1637.TM1637(board.GP5, board.GP4)
display.brightness(1)

led = DigitalInOut(board.LED)
led.direction = Direction.OUTPUT

MATRIX_LEDS = 64
pixels = NeoPixel(board.GP17, MATRIX_LEDS, auto_write=False)

# Colors
BLACK = (0, 0, 0)
BACKGROUND = (0, 0, 1)
SNAKE_BODY = (0, 6, 0)
SNAKE_HEAD = (2, 6, 2)
APPLE_RED = (5, 0, 0)

START_SNAKE = [
    (1, 4),
    (1, 3),
    (1, 2),
    (1, 1),
    (1, 0),
]

SNAKE_SEGS = START_SNAKE[:]

SNAKE_DIRECTION = (1, 0)
START_DIRECTION = (1, 0)

RUNNING = True

APPLE_POS = (7, 7)  # 27
APPLE_COUNT = 10


def clear():
    for ix in range(MATRIX_LEDS):
        pixels[ix] = BACKGROUND


def render(pos, color):
    (x, y) = pos
    ix = y * 8 + x

    pixels[ix] = color


def render_apple():
    if APPLE_POS is not None:
        render(APPLE_POS, APPLE_RED)


def render_snake():
    print("\33c")
    for i, seg in enumerate(SNAKE_SEGS[1:]):
        (r, g, b) = SNAKE_BODY
        r = max(r - i * 1, 0)
        g = max(g - i * 1, 1)
        b = max(b - i * 1, 0)
        # print(f"{(r,g,b)}")
        if (r, g, b) > (0, 0, 0):
            render(seg, (r, g, b))
    render(SNAKE_SEGS[0], SNAKE_HEAD)


def move_snake():
    old_head = SNAKE_SEGS[0]
    new_head = (
        (old_head[0] + SNAKE_DIRECTION[0]) % 8,
        (old_head[1] + SNAKE_DIRECTION[1]) % 8,
    )
    SNAKE_SEGS.insert(0, new_head)
    if new_head != APPLE_POS:
        SNAKE_SEGS.pop(-1)
    pass


def turn_snake():
    (x, y) = SNAKE_DIRECTION
    return (y, x)


def seek(old_dir, apple_pos, head_pos):  # -> [int, int]
    dist_x = apple_pos[0] - head_pos[0]
    dist_y = apple_pos[1] - head_pos[1]

    new_dir = old_dir

    if abs(dist_x) > abs(dist_y):
        if dist_x > 0:
            new_dir = (1, 0)
        else:
            new_dir = (-1, 0)

    elif abs(dist_x) < abs(dist_y):
        if dist_y > 0:
            new_dir = (0, 1)
        else:
            new_dir = (0, -1)

    if (
        old_dir[0] == new_dir[0] == 0 or old_dir[1] == new_dir[1] == 0
    ) and old_dir != new_dir:
        return old_dir

    return new_dir


def place_random_new_apple():
    global APPLE_POS
    # APPLE_POS = (random.randrange(0, 7), random.randrange(0, 7))

    all_fields = [(x, y) for x in range(7) for y in range(7)]
    free_field = list(filter(lambda f: f not in SNAKE_SEGS, all_fields))
    APPLE_POS = random.choice(free_field)


def snake_head():
    return SNAKE_SEGS[0]


def snake_tongue():
    (px, py) = SNAKE_SEGS[0]
    (dx, dy) = SNAKE_DIRECTION
    return (px + dx, py + dy)


def check_game_rules():
    global RUNNING
    global SNAKE_SEGS
    global SNAKE_DIRECTION
    global APPLE_COUNT
    global APPLE_POS

    if snake_tongue() in SNAKE_SEGS[1:]:
        SNAKE_DIRECTION = turn_snake()

    if snake_head() in SNAKE_SEGS[1:]:
        # RUNNING = False
        # clear()
        pixels.show()
        SNAKE_SEGS = SNAKE_SEGS[-3:-1]

    if snake_head() == APPLE_POS:
        APPLE_COUNT = APPLE_COUNT - 1
        if APPLE_COUNT > 0:
            place_random_new_apple()
        else:
            APPLE_POS = None


try:
    while True:
        while RUNNING:
            # led.value = not led.value
            pixels.fill(BACKGROUND)
            time.sleep(0.1)
            # time.sleep(0.6)
            render_snake()
            render_apple()
            if APPLE_COUNT > 0:
                move_snake()
                SNAKE_DIRECTION = seek(SNAKE_DIRECTION, APPLE_POS, SNAKE_SEGS[0])

            if int(time.monotonic()) % 10 == 0:
                APPLE_COUNT = APPLE_COUNT + 1
                if APPLE_POS is None:
                    place_random_new_apple()

            # display.number(len(SNAKE_SEGS))
            display.numbers(APPLE_COUNT, len(SNAKE_SEGS))
            # display.number(int(time.monotonic()))
            # display.numbers(SNAKE_DIRECTION[0], SNAKE_DIRECTION[1])
            pixels.show()

            check_game_rules()
        time.sleep(0.3)
        clear()
        pixels.show()
        time.sleep(0.3)
        display.scroll("game over")
        SNAKE_SEGS = START_SNAKE[:]
        SNAKE_DIRECTION = START_DIRECTION
        RUNNING = True


finally:
    display.show("    ")
    pass
