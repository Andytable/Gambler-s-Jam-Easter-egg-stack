import pygame

pygame.init()
screen = pygame.display.set_mode((960, 540))
pygame.display.set_caption("game")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)

maps = [
    [(360,480,240), (160,390,165), (395,300,170), (180,210,150), (0,120,130)],
    [(360,480,240), (650,390,140), (440,300,140), (220,210,150), (35,120,130)],
    [(360,480,240), (210,390,120), (40,300,125), (255,210,130), (465,120,145)],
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
            map_number = 2 if white else 1
            enemy_alive = True
            spawn()
        else:
            game_over = True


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
        pygame.draw.rect(screen, color, player)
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
