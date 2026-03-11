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
SNAKE_BODY = (0, 60, 0)
FADE_LENGTH = 6
SNAKE_HEAD = (20, 60, 20)
APPLE_RED = (25, 0, 0)

BOARD_SIZE = 8

START_DIRECTION = (1, 0)
START_SNAKE = [
    (1, 4),
    (1, 3),
    (1, 2),
    (1, 1),
    (1, 0),
]


class Snake:
    def __init__(self):
        self.segments = START_SNAKE[:]
        self.direction = START_DIRECTION
        self.running = True
        self.apple_pos = (7, 7)
        self.apple_count = 10
        self.sleep_time = 0.1

    @property
    def head(self):
        return self.segments[0]

    @property
    def tongue(self):
        px, py = self.head
        dx, dy = self.direction
        return (px + dx, py + dy)

    def set_pixel(self, pos, color):
        x, y = pos
        pixels[y * BOARD_SIZE + x] = color

    def render_apple(self):
        if self.apple_pos is not None:
            self.set_pixel(self.apple_pos, APPLE_RED)

    def render_snake(self):
        print("\33c")
        tail_start = len(self.segments) - FADE_LENGTH
        for i, seg in enumerate(self.segments[1:]):
            fade = max(i - tail_start, 0)
            r, g, b = SNAKE_BODY
            color = (max(r - fade, 0), max(g - fade, 1), max(b - fade, 0))
            if color > BLACK:
                self.set_pixel(seg, color)
        self.set_pixel(self.head, SNAKE_HEAD)

    def move(self):
        hx, hy = self.head
        dx, dy = self.direction
        new_head = ((hx + dx) % BOARD_SIZE, (hy + dy) % BOARD_SIZE)
        self.segments.insert(0, new_head)
        if new_head != self.apple_pos:
            self.segments.pop()

    def turned(self):
        x, y = self.direction
        return (y, x)

    def seek(self, apple_pos):
        old_dir = self.direction
        dist_x = apple_pos[0] - self.head[0]
        dist_y = apple_pos[1] - self.head[1]

        if abs(dist_x) > abs(dist_y):
            new_dir = (1, 0) if dist_x > 0 else (-1, 0)
        elif abs(dist_x) < abs(dist_y):
            new_dir = (0, 1) if dist_y > 0 else (0, -1)
        else:
            return old_dir

        # Prevent reversing direction (180° turn)
        if new_dir == (-old_dir[0], -old_dir[1]):
            return old_dir

        return new_dir

    def place_random_apple(self):
        all_fields = [(x, y) for x in range(BOARD_SIZE) for y in range(BOARD_SIZE)]
        free_fields = [f for f in all_fields if f not in self.segments]
        self.apple_pos = random.choice(free_fields)

    def check_rules(self):
        if self.tongue in self.segments[1:]:
            self.direction = self.turned()

        if self.head in self.segments[1:]:
            self.running = False
            pixels.fill(BLACK)

        if self.head == self.apple_pos:
            self.apple_count -= 1
            if self.apple_count > 0:
                self.place_random_apple()
            else:
                self.apple_pos = None

    def step(self):
        pixels.fill(BACKGROUND)
        time.sleep(self.sleep_time)
        self.render_snake()
        self.render_apple()

        if self.apple_count > 0:
            self.move()
            self.direction = self.seek(self.apple_pos)

        if int(time.monotonic()) % 10 == 0:
            self.apple_count += 1
            if self.apple_pos is None:
                self.place_random_apple()

        display.numbers(self.apple_count, len(self.segments))
        pixels.show()
        self.check_rules()

    def run(self):
        while self.running:
            self.step()
        self.reset()

    def reset(self):
        self.segments = self.segments[:3]
        self.direction = START_DIRECTION
        self.running = True

    def reset2(self):
        time.sleep(0.3)
        pixels.fill(BLACK)
        pixels.show()
        time.sleep(0.3)
        display.scroll("game over")
        self.segments = START_SNAKE[:]
        self.direction = START_DIRECTION
        self.running = True


game = Snake()

try:
    while True:
        game.run()
finally:
    display.show("    ")
