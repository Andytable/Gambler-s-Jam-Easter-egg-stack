
import random
import math
import pygame

#andy we need music andy this is mad boring
#what else:
#Design more levels or add moving/crumbling platforms
# make the levels more interesting? right now its fine but i feel like the switch mechanic is not needed and we should make it more key
#so like that means add some spikes andm oving platforms and breaking plotforms
#and uhh levels where you HAVE tos witch

pygame.init()

screen = pygame.display.set_mode((960, 540))
pygame.display.set_caption("CRANKED TO 11")
clock = pygame.time.Clock()

font = pygame.font.Font(None, 32)
small_font = pygame.font.Font(None, 24)
title_font = pygame.font.Font(None, 100)
timer_font = pygame.font.Font(None, 64)

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (235, 35, 45)

maps = [
    [
        (360, 480, 240, "n", "a"),
        (500, 400, 140, "n", "a"),
        (300, 320, 140, "n", "a"),
        (500, 230, 140, "n", "a"),
        (350, 130, 160, "n", "a")
    ],
    [
        (360, 480, 240, "n", "a"),
        (520, 400, 140, "n", "b"),
        (300, 320, 140, "n", "w"),
        (520, 230, 140, "n", "b"),
        (350, 130, 160, "n", "a")
    ],
    [
        (360, 480, 240, "n", "a"),
        (500, 400, 140, "m", "a"),
        (300, 320, 140, "n", "a"),
        (500, 230, 140, "m", "a"),
        (350, 130, 160, "n", "a")
    ],
    [
        (360, 480, 240, "n", "a"),
        (500, 400, 140, "c", "a"),
        (300, 320, 140, "n", "a"),
        (500, 230, 140, "c", "a"),
        (350, 130, 160, "n", "a")
    ],
    [
        (360, 480, 240, "n", "a"),
        (520, 400, 140, "c", "b"),
        (300, 320, 140, "m", "a"),
        (520, 230, 140, "c", "w"),
        (350, 130, 160, "m", "a")
    ]
]

spike_maps = [
    [],
    [(610, 386, 32)],
    [(570, 386, 35), (320, 306, 30)],
    [(540, 386, 35)],
    [(600, 386, 35), (340, 306, 35)]
]

player = pygame.Rect(0, 0, 20, 20)
door = pygame.Rect(0, 0, 34, 48)
enemy = pygame.Rect(0, 0, 24, 24)

best_time = None
triangle_angle = 0
shake = 0
transition = 0
transition_color = WHITE

door_open = 0
level_transition = 0

DASH_MAX = 45
dash_cooldown = 0


def platform_active(p):
    return (
        p["mode"] == "a"
        or (p["mode"] == "b" and not white)
        or (p["mode"] == "w" and white)
    )


def make_map():
    global platforms, enemy_dir, spikes
    platforms = []
    for x, y, width, kind, mode in maps[map_number]:
        if white:
            x = 960 - x - width
        platforms.append({
            "rect": pygame.Rect(x, y, width, 4),
            "kind": kind,
            "mode": mode,
            "dx": 2 if kind == "m" else 0,
            "broken": False,
            "timer": 0})
    door.midbottom = platforms[-1]["rect"].midtop
    enemy.midbottom = platforms[2]["rect"].midtop
    enemy_dir = 1
    spikes = []
    for x, y, width in spike_maps[map_number]:
        if white:
            x = 960 - x - width
            spikes.append({"rect": pygame.Rect(x, y - 14, width, 14),"width": width})

def spawn():
    global speed_y, jumps, direction, dash, can_dash
    global on_ground, trail, coyote, dash_cooldown

    player.midbottom = (480, 480)

    speed_y = 0
    jumps = 2
    direction = 1
    dash = 0
    can_dash = True
    dash_cooldown = 0
    on_ground = True
    coyote = 0
    trail = []


def reset():
    global map_number, white, enemy_alive, start
    global game_over, seconds, deaths, won
    global elapsed_ms, transition, shake
    global door_open, level_transition, death_particles

    map_number = 0
    white = False
    enemy_alive = True
    start = None
    game_over = False
    won = False
    deaths = 0
    seconds = 60
    elapsed_ms = 0

    transition = 0
    shake = 0
    door_open = 0
    level_transition = 0
    death_particles = []

    make_map()
    spawn()

def kill_player():
    global deaths, shake

    deaths += 1
    shake = 8
    spawn()

def press(key):
    global start, white, speed_y, jumps, on_ground
    global dash, can_dash, coyote, transition
    global transition_color, dash_cooldown

    if key == pygame.K_r:
        reset()
        return

    if game_over:
        return

    if start is None:
        start = pygame.time.get_ticks()

    if key == pygame.K_x and transition == 0:
        white = not white
        transition = 255
        transition_color = BLACK if white else WHITE
        can_dash = True
        dash_cooldown = 0
        make_map()

    if key == pygame.K_z and (jumps > 0 or coyote > 0) and dash == 0:
        speed_y = -12

        if coyote > 0:
            coyote = 0
            jumps = 1
        else:
            jumps -= 1

        on_ground = False

    if key == pygame.K_c and can_dash and dash == 0:
        trail.clear()
        dash = 11
        can_dash = False
        dash_cooldown = DASH_MAX
        speed_y = 0


def release(key):
    global speed_y

    if key == pygame.K_z and speed_y < 0:
        speed_y *= 0.5


def move(keys):
    global speed_y, direction, dash, jumps
    global on_ground, can_dash, coyote
    global enemy_alive, enemy_dir, map_number
    global game_over, won, shake, best_time
    global door_open, level_transition, dash_cooldown

    if dash_cooldown > 0:
        dash_cooldown -= 1
        if dash_cooldown == 0:
            can_dash = True

    for p in platforms:
        rect = p["rect"]

        if p["kind"] == "m":
            if (
                player.bottom <= rect.top + 3
                and player.bottom >= rect.top - 3
                and player.right > rect.left
                and player.left < rect.right
            ):
                player.x += p["dx"]

            rect.x += p["dx"]

            if rect.left <= 40 or rect.right >= 920:
                p["dx"] *= -1

        elif p["kind"] == "c" and platform_active(p):
            if p["broken"]:
                p["timer"] -= 1

                if p["timer"] <= 0:
                    p["broken"] = False
                    p["timer"] = 0

            elif p["timer"] > 0:
                p["timer"] -= 1

                if p["timer"] <= 0:
                    p["broken"] = True
                    p["timer"] = 120

    if platforms[-1]["kind"] == "m":
        door.midbottom = platforms[-1]["rect"].midtop

    if enemy_alive:
        enemy.x += enemy_dir * 2

        if platforms[2]["kind"] == "m":
            enemy.x += platforms[2]["dx"]

        if (
            enemy.left <= platforms[2]["rect"].left
            or enemy.right >= platforms[2]["rect"].right
        ):
            enemy_dir *= -1
            enemy.x = max(
                platforms[2]["rect"].left,
                min(enemy.x, platforms[2]["rect"].right - enemy.width)
            )

    else:
        door_open = min(1, door_open + 0.045)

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

        if keys[pygame.K_UP] and (
            player.left <= 0 or player.right >= 960
        ):
            speed_y = -4

    player.x = max(0, min(player.x, 960 - player.width))

    old_bottom = player.bottom
    player.y = max(40, player.y + round(speed_y))

    was_grounded = on_ground
    if on_ground:
        coyote = 6
    elif coyote > 0:
        coyote -= 1

    on_ground = False

    for p in platforms:
        if not platform_active(p) or p["broken"]:
            continue

        rect = p["rect"]

        if player.right > rect.left and player.left < rect.right:
            if old_bottom <= rect.top <= player.bottom:
                player.bottom = rect.top
                speed_y = 0
                jumps = 2
                # Refresh on landing, not every frame of a ground dash.
                if not was_grounded and not attacking:
                    can_dash = True
                    dash_cooldown = 0
                on_ground = True
                coyote = 6

                if p["kind"] == "c" and p["timer"] == 0:
                    p["timer"] = 25

    player.x = max(0, min(player.x, 960 - player.width))

    for spike in spikes:
        if player.colliderect(spike["rect"]):
            kill_player()
            return

    if enemy_alive and player.colliderect(enemy):
        if attacking:
            enemy_alive = False
            shake = 10
        else:
            kill_player()
            return

    if player.top > 540:
        kill_player()
        return

    if not enemy_alive:
        door_open = min(1, door_open + 0.045)

    if not enemy_alive and player.colliderect(door):
        if map_number < len(maps) - 1:
            map_number += 1
            enemy_alive = True
            door_open = 0
            level_transition = 30

            make_map()
            spawn()

        else:
            won = True
            game_over = True

            if best_time is None or elapsed_ms < best_time:
                best_time = elapsed_ms

def draw_player(ox=0, oy=0):
    global triangle_angle
    outer_color = BLACK if white else WHITE
    inner_color = WHITE if white else BLACK
    outer = pygame.Rect(player.x + ox - 4,player.y + oy - 4,28, 28)

    inner = pygame.Rect(
        player.x + ox + 3,
        player.y + oy + 3,
        14, 14
    )

    pygame.draw.rect(screen, outer_color, outer)
    pygame.draw.rect(screen, inner_color, inner)

    triangle_angle = (triangle_angle + 3) % 360

    center = inner.center
    points = []

    for i in range(3):
        angle = math.radians(triangle_angle + i * 120 - 90)

        x = center[0] + math.cos(angle) * 7
        y = center[1] + math.sin(angle) * 7

        points.append((x, y))

    pygame.draw.polygon(screen, outer_color, points)


def draw_spikes(color, ox, oy):
    for spike in spikes:
        rect = spike["rect"]
        width = spike["width"]

        count = max(1, width // 12)
        segment = width / count

        for i in range(count):
            x = rect.left + i * segment

            points = [
                (int(x + ox), int(rect.bottom + oy)),
                (int(x + segment / 2 + ox), int(rect.top + oy)),
                (int(x + segment + ox), int(rect.bottom + oy))
            ]

            pygame.draw.polygon(screen, color, points)


def draw_door(color, ox, oy):
    x = door.x + ox
    y = door.y + oy

    pygame.draw.rect(
        screen, color,
        (x, y, door.width, door.height), 2
    )

    opening = int(door.width * door_open)
    panel_width = max(0, door.width - opening)

    if panel_width > 0:
        pygame.draw.rect(
            screen, color,
            (x, y, panel_width, door.height)
        )

    if door_open < 1:
        pygame.draw.circle(
            screen,
            BLACK if not white else WHITE,
            (x + door.width // 2, y + door.height // 2),
            3
        )


def draw_hud(color):
    bar_x, bar_y = 20, 52
    bar_width = 90
    bar_height = 4

    pygame.draw.rect(
        screen, color,
        (bar_x, bar_y, bar_width, bar_height), 1
    )

    progress = 1 - dash_cooldown / DASH_MAX

    if can_dash:
        progress = 1

    pygame.draw.rect(
        screen, color,
        (bar_x, bar_y, int(bar_width * progress), bar_height)
    )

    dash_label = small_font.render("DASH", True, color)
    screen.blit(dash_label, (bar_x, bar_y - 22))

    jump_x = 140
    jump_y = 53

    jump_label = small_font.render("JUMP", True, color)
    screen.blit(jump_label, (jump_x, jump_y - 23))

    for i in range(2):
        pygame.draw.rect(
            screen,
            color if jumps > i else (100, 100, 100),
            (jump_x + i * 15, jump_y, 9, 5)
        )


def draw():
    global shake, transition, level_transition

    color = BLACK if white else WHITE
    background = WHITE if white else BLACK

    screen.fill(background)

    ox, oy = 0, 0

    if shake > 0:
        ox = random.randint(-4, 4)
        oy = random.randint(-4, 4)
        shake -= 1

    if start is None:
        title_text = title_font.render(
            "CRANKED TO 11", True, color
        )

        subtitle = small_font.render(
            "A WORLD BETWEEN TWO SIDES", True, color
        )

        screen.blit(
            title_text,
            title_text.get_rect(center=(480, 200))
        )

        screen.blit(
            subtitle,
            subtitle.get_rect(center=(480, 260))
        )

        pygame.draw.line(
            screen, color, (300, 295), (660, 295), 2
        )

        pygame.draw.circle(screen, color, (465, 350), 23)
        pygame.draw.circle(screen, background, (495, 350), 23)
        pygame.draw.circle(screen, color, (495, 350), 23, 2)

        pygame.draw.polygon(
            screen, color,
            [(480, 325), (460, 365), (500, 365)], 2
        )

        pulse = abs(pygame.time.get_ticks() % 1200 - 600) / 600

        hint = small_font.render(
            "PRESS ANY KEY TO BEGIN", True, color
        )

        hint.set_alpha(int(100 + pulse * 155))

        screen.blit(
            hint,
            hint.get_rect(center=(480, 415))
        )

        playable = font.render(
            "PLAYABLE IN 1 MINUTE", True, color
        )

        screen.blit(playable,playable.get_rect(center=(480, 465)))

        controls = small_font.render(
            "ARROWS: MOVE     Z: JUMP     X: SWITCH     C: DASH",
            True, color)

        screen.blit(
            controls,
            controls.get_rect(center=(480, 490))
        )

        objective = small_font.render(
            "DASH INTO THE ENEMY TO UNLOCK THE EXIT",
            True, color
        )

        screen.blit(
            objective,
            objective.get_rect(center=(480, 515))
        )

    elif game_over:
        if won:
            title_str = "YOU WIN!"

            stats_str = (
                f"Time: {elapsed_ms / 1000:.2f}s   |   "
                f"Best Time: {best_time / 1000:.2f}s   |   "
                f"Deaths: {deaths}"
            )

        else:
            title_str = "TIME'S UP!"

            stats_str = (
                f"Reached Level {map_number + 1}/{len(maps)}"
                f"   |   Deaths: {deaths}"
            )

        title = font.render(title_str, True, color)
        stats = small_font.render(stats_str, True, color)
        hint = small_font.render("Press R to Play Again", True, color)

        screen.blit(title, title.get_rect(center=(480, 220)))
        screen.blit(stats, stats.get_rect(center=(480, 270)))
        screen.blit(hint, hint.get_rect(center=(480, 320)))

    else:
        for p in platforms:
            if not platform_active(p) or p["broken"]:
                continue

            rect = p["rect"].move(ox, oy)

            if p["kind"] == "c":
                if p["timer"] == 0 or p["timer"] % 4 < 2:
                    for seg_x in range(rect.left, rect.right, 14):
                        pygame.draw.line(
                            screen,
                            color,
                            (seg_x, rect.y),
                            (min(seg_x + 8, rect.right), rect.y),
                            2
                        )

            else:
                pygame.draw.rect(screen, color, rect)

        draw_spikes(color, ox, oy)
        draw_door(color, ox, oy)

        if enemy_alive:
            pygame.draw.circle(
                screen,
                color,
                (enemy.centerx + ox, enemy.centery + oy),
                12
            )

        for box in trail:
            pygame.draw.rect(
                screen,
                color,
                box.move(ox, oy),
                1
            )

        draw_player(ox, oy)

        # Timer
        if seconds <= 10:
            intensity = (10 - seconds) / 10
            shake_amount = int(1 + intensity * 5)

            tx = random.randint(-shake_amount, shake_amount)
            ty = random.randint(-shake_amount, shake_amount)

            timer_color = (
                RED if pygame.time.get_ticks() % 300 < 200
                else color
            )

            current_timer_font = pygame.font.Font(
                None, 64 + int(intensity * 8)
            )

        else:
            tx, ty = 0, 0
            timer_color = color
            current_timer_font = timer_font

        timer_surface = current_timer_font.render(
            f"00:{seconds:02d}", True, timer_color
        )

        screen.blit(
            timer_surface,
            timer_surface.get_rect(
                center=(480 + tx, 40 + ty)
            )
        )

        lvl_text = small_font.render(
            f"LEVEL {map_number + 1}/{len(maps)}",
            True, color
        )

        screen.blit(lvl_text, (820, 18))

        death_text = small_font.render(
            f"DEATHS: {deaths}", True, color
        )

        screen.blit(death_text, (820, 42))

        draw_hud(color)

    # World switch transition
    if transition > 0:
        fade = pygame.Surface((960, 540))
        fade.fill(transition_color)
        fade.set_alpha(transition)
        screen.blit(fade, (0, 0))

        transition = max(0, transition - 15)

    # Level transition
    if level_transition > 0:
        fade = pygame.Surface((960, 540))
        fade.fill(color)

        fade.set_alpha(
            int(180 * (level_transition / 30))
        )

        screen.blit(fade, (0, 0))
        level_transition -= 1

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

        if event.type == pygame.KEYUP:
            release(event.key)

    if start is not None and not game_over:
        elapsed_ms = pygame.time.get_ticks() - start
        seconds = max(0, 60 - elapsed_ms // 1000)

        if seconds <= 0:
            game_over = True
        else:
            move(pygame.key.get_pressed())

    draw()

pygame.quit()
