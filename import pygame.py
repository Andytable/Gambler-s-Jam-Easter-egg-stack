import pygame
from pathlib import Path

pygame.init()
screen = pygame.display.set_mode((960, 540))
pygame.display.set_caption("game")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)

folder = Path(__file__).parent / "assets" / "knight"


def load_frames(name):
    sheet = pygame.image.load(folder / name).convert_alpha()

    # The original blue shades get brighter as the green value increases.
    for y in range(sheet.get_height()):
        for x in range(sheet.get_width()):
            pixel = sheet.get_at((x, y))
            if pixel.a == 0:
                continue
            if pixel.g >= 80:
                sheet.set_at((x, y), "white")
            else:
                sheet.set_at((x, y), "black")

    # Each frame is 16 pixels wide. Double it without smoothing.
    frames = []
    for x in range(0, sheet.get_width(), 16):
        frame = sheet.subsurface((x, 0, 16, 16))
        frames.append(pygame.transform.scale(frame, (32, 32)))
    return frames


idle = load_frames("knightIdle.png")
walk = load_frames("knightWalk.png")
jump, fall = load_frames("knightJumpFall.png")
dash_image = load_frames("knightDash.png")[0]

# Each platform has an x position, a y position and a width.
maps = [
    [(360,480,240), (160,390,165), (395,300,170), (180,210,150), (0,120,130)],
    [(360,480,240), (650,390,140), (440,300,140), (220,210,150), (35,120,130)],
]

player = pygame.Rect(0, 0, 20, 20)
door = pygame.Rect(0, 0, 34, 48)
enemy = pygame.Rect(0, 0, 24, 24)


def spawn():
    global speed_y, jumps, direction, dash, can_dash, on_ground, trail
    player.midbottom = (480, 480)
    speed_y = 0
    jumps = 2
    direction = 1
    dash = 0
    can_dash = True
    on_ground = True
    trail = []


def reset():
    global map_number, white, enemy_alive, start, game_over, seconds
    map_number = 0
    white = False
    enemy_alive = True
    start = None
    game_over = False
    seconds = 60
    spawn()


def make_map():
    platforms = []
    for x, y, width in maps[map_number]:
        if white:
            x = 960 - x - width
        platforms.append(pygame.Rect(x, y, width, 2))

    door.midbottom = platforms[-1].midtop
    enemy.midbottom = platforms[2].midtop
    return platforms


def press(key):
    global start, white, speed_y, jumps, on_ground, dash, can_dash
    if key == pygame.K_r:
        reset()
        return
    if game_over:
        return

    if start is None:
        start = pygame.time.get_ticks()

    if key == pygame.K_x:
        white = not white

    if key == pygame.K_z and jumps > 0 and dash == 0:
        speed_y = -12
        jumps -= 1
        on_ground = False

    if key == pygame.K_c and can_dash and not on_ground:
        trail.clear()
        dash = 11
        can_dash = False
        speed_y = 0


def move(keys, platforms):
    global speed_y, direction, dash, jumps, on_ground, can_dash
    global enemy_alive, map_number, game_over

    attacking = dash > 0
    if attacking:
        trail.append(player.copy())
        player.x += direction * 17
        dash -= 1
    else:
        if trail:
            trail.pop(0)
        if keys[pygame.K_LEFT]:
            direction = -1
            player.x -= 5
        if keys[pygame.K_RIGHT]:
            direction = 1
            player.x += 5

        speed_y = min(speed_y + 0.6, 16)
        if keys[pygame.K_UP] and (player.left <= 0 or player.right >= 960):
            speed_y = -4

    player.x = max(0, min(player.x, 960 - player.width))
    old_bottom = player.bottom
    player.y = max(40, player.y + round(speed_y))
    on_ground = False

    # Only land when falling onto a platform from above.
    for platform in platforms:
        if player.right > platform.left and player.left < platform.right:
            if old_bottom <= platform.top <= player.bottom:
                player.bottom = platform.top
                speed_y = 0
                jumps = 2
                can_dash = True
                on_ground = True

    if enemy_alive and player.colliderect(enemy):
        if attacking:
            enemy_alive = False
        else:
            spawn()

    if player.top > 540:
        spawn()

    if on_ground and player.colliderect(door):
        if map_number == 0:
            map_number = 1
            enemy_alive = True
            spawn()
        else:
            game_over = True


def draw_player():
    keys = pygame.key.get_pressed()
    time = pygame.time.get_ticks()
    if dash > 0:
        image = dash_image
    elif not on_ground:
        image = jump if speed_y < 0 else fall
    elif keys[pygame.K_LEFT] or keys[pygame.K_RIGHT]:
        image = walk[(time // 100) % len(walk)]
    else:
        image = idle[(time // 450) % len(idle)]

    if direction == -1:
        image = pygame.transform.flip(image, True, False)
    if white:
        # White minus each pixel swaps black and white, keeping transparency.
        inverted = image.copy()
        inverted.fill("white", special_flags=pygame.BLEND_RGB_MAX)
        inverted.blit(image, (0, 0), special_flags=pygame.BLEND_RGB_SUB)
        image = inverted

    # Align the feet with the platform, keeping the old collision box.
    screen.blit(image, image.get_rect(midbottom=player.midbottom))


def draw():
    color = "white"
    background = "black"
    if white:
        color = "black"
        background = "white"
    screen.fill(background)

    if game_over or start is None:
        message = "game end" if game_over else "game start"
        text = font.render(message, True, color)
        screen.blit(text, text.get_rect(center=(480, 270)))
    else:
        for platform in make_map():
            pygame.draw.rect(screen, color, platform)
        pygame.draw.rect(screen, color, door, 2)
        if enemy_alive:
            pygame.draw.circle(screen, color, enemy.center, 12)
        for box in trail:
            pygame.draw.rect(screen, color, box, 1)
        draw_player()
        screen.blit(font.render(str(seconds), True, color), (20, 14))

    pygame.display.flip()


reset()
running = True
while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            press(event.key)

    if start is not None and not game_over:
        seconds = 60 - (pygame.time.get_ticks() - start) // 1000
        if seconds <= 0:
            game_over = True
        else:
            move(pygame.key.get_pressed(), make_map())

    draw()

pygame.quit()
