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

# Matrix configuration
MATRIX_WIDTH = 8
MATRIX_HEIGHT = 8

# Colors
BLACK = (0, 0, 0)
GREEN = (0, 32, 0)
YELLOW = (25, 0, 26)
BRIGHT_GREEN = (100, 255, 100)
RED = (25, 0, 0)
BLUE = (0, 0, 255)

APPLE_POS = (7, 7)  # 27

START_SNAKE = [
    (1, 4),
    (1, 3),
    (1, 2),
    (1, 1),
    (1, 0),
]

SNAKE_SEGS = [
    (1, 4),
    (1, 3),
    (1, 2),
    (1, 1),
    (1, 0),
]

SNAKE_DIRECTION = (1, 0)
START_DIRECTION = (1, 0)

RUNNING=True

def render(pos, color):
    (x, y) = pos
    ix = y * 8 + x

    pixels[ix] = color


def render_apple():
    render(APPLE_POS, RED)


def render_snake():
    print("\33c")
    for (i, seg) in enumerate(SNAKE_SEGS[1:]):
        (r,g,b) = GREEN
        r = max(r - i*1, 0)
        g = max(g - i*1, 1)
        b = max(b - i*1, 0)
        # print(f"{(r,g,b)}")
        if (r,g,b) > (0,0,0):
            render(seg, (r,g,b))
    render(SNAKE_SEGS[0], YELLOW)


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

def turn():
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

    if (old_dir[0] == new_dir[0] == 0 or old_dir[1] == new_dir[1] == 0) and old_dir != new_dir:
        return old_dir

    return new_dir


def random_new_apple_pos():
    global APPLE_POS
    # APPLE_POS = (random.randrange(0, 7), random.randrange(0, 7))

    all_fields = [(x,y) for x in range(7) for y in range(7)]
    free_field = list(filter(lambda f: f not in SNAKE_SEGS, all_fields))
    APPLE_POS = random.choice(free_field)

def snake_head():
    return SNAKE_SEGS[0]

def snake_tongue():
    (px, py) = SNAKE_SEGS[0]
    (dx,dy) = SNAKE_DIRECTION
    return (px+dx, py+dy)

def check_game_rules():
    global RUNNING
    global SNAKE_SEGS
    global SNAKE_DIRECTION

    if snake_tongue() in SNAKE_SEGS[1:]:
        SNAKE_DIRECTION = turn()

    if snake_head() in SNAKE_SEGS[1:]:
        # RUNNING = False
        # clear()
        pixels.show()
        SNAKE_SEGS = SNAKE_SEGS[-3:-1]

    if snake_head() == APPLE_POS:
        random_new_apple_pos()

def clear():
    for ix in range(MATRIX_LEDS):
        pixels[ix] = (1,1,0)

try:
    while True:
        while RUNNING:
            # led.value = not led.value
            pixels.fill((0,0,1))
            time.sleep(0.1)
            # time.sleep(0.6)
            render_snake()
            render_apple()
            move_snake()
            SNAKE_DIRECTION = seek(SNAKE_DIRECTION, APPLE_POS, SNAKE_SEGS[0])
            display.number(len(SNAKE_SEGS))
            # display.numbers(SNAKE_DIRECTION[0], SNAKE_DIRECTION[1])
            pixels.show()

            check_game_rules()
        time.sleep(.3)
        clear()
        pixels.show()
        time.sleep(.3)
        display.scroll("game over")
        SNAKE_SEGS = START_SNAKE[:]
        SNAKE_DIRECTION = START_DIRECTION
        RUNNING = True


finally:
    display.show("    ")
    pass
