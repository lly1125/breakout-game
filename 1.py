import pygame
import random

pygame.init()

WIDTH, HEIGHT = 960, 920
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("打砖块")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_TEXT = (20, 20, 20)
GREEN = (60, 220, 60)
BLUE = (40, 100, 220)
YELLOW = (255, 200, 0)
RED_POWER = (230, 70, 70)
ORANGE_BRICK = (255, 150, 60)
YELLOW_BRICK = (255, 210, 70)
GREEN_BRICK = (80, 210, 110)
BLUE_BRICK = (80, 140, 255)
PURPLE_BRICK = (170, 90, 255)
RED_BRICK = (255, 90, 90)
CYAN_BRICK = (90, 230, 230)
PINK_BRICK = (255, 130, 180)

brick_colors = [
    RED_BRICK,
    ORANGE_BRICK,
    YELLOW_BRICK,
    GREEN_BRICK,
    BLUE_BRICK,
    PURPLE_BRICK,
    CYAN_BRICK,
    PINK_BRICK
]

paddle_w = 180
paddle_h = 18
paddle_start_x = WIDTH // 2 - paddle_w // 2
paddle_x = paddle_start_x
paddle_y = HEIGHT - 70
paddle_speed = 15

ball_r = 14
ball_speed = 12

ball_list = []

brick_size = 60
brick_gap = 4
brick_list = []
powerup_list = []

rows = 8
cols = 13
total_brick_w = cols * brick_size + (cols - 1) * brick_gap
start_x = (WIDTH - total_brick_w) // 2
start_y = 60
brick_bottom = start_y + rows * (brick_size + brick_gap) - brick_gap

for row in range(rows):
    for col in range(cols):
        if col % 2 == 0:
            bx = start_x + col * (brick_size + brick_gap)
            by = start_y + row * (brick_size + brick_gap)
            brick_list.append({
                "rect": pygame.Rect(bx, by, brick_size, brick_size),
                "color": brick_colors[row % len(brick_colors)]
            })

try:
    font = pygame.font.SysFont("simhei", 30)
except:
    font = pygame.font.SysFont(None, 30)

def draw_text(text, color, y):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH // 2, y))
    screen.blit(surf, rect)

def reset_ball():
    global paddle_x, ball_list
    paddle_x = paddle_start_x
    ball_list = [[
        paddle_x + paddle_w // 2,
        paddle_y - ball_r - 8,
        0, -ball_speed
    ]]

lives = 1
score = 0
game_over = False
win = False
running = True
start = False

reset_ball()

powerup_timer = 0
POWERUP_INTERVAL = 8000
MAX_POWERUP = 2

while running:
    dt = clock.tick(60)
    powerup_timer += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if not start and not game_over and not win:
                    start = True

    if not game_over and not win:
        paddle_rect = pygame.Rect(paddle_x, paddle_y, paddle_w, paddle_h)

        if start:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT] and paddle_x > 0:
                paddle_x -= paddle_speed
            if keys[pygame.K_RIGHT] and paddle_x + paddle_w < WIDTH:
                paddle_x += paddle_speed

        if start:
            if powerup_timer >= POWERUP_INTERVAL and len(powerup_list) < MAX_POWERUP:
                powerup_timer = 0
                r = random.random()
                typ = "life" if r < 0.3 else "multiball"
                px = random.randint(20, WIDTH - 44)
                py = random.randint(brick_bottom + 15, paddle_y - 60)
                powerup_list.append({
                    "rect": pygame.Rect(px, py, 24, 24),
                    "type": typ
                })

            for ball in ball_list:
                bx, by, bdx, bdy = ball
                bx += bdx
                by += bdy

                if bx <= ball_r or bx >= WIDTH - ball_r:
                    bdx = -bdx
                if by <= ball_r:
                    bdy = -bdy

                ball_rect = pygame.Rect(bx - ball_r, by - ball_r,
                                        ball_r * 2, ball_r * 2)

                if ball_rect.colliderect(paddle_rect) and bdy > 0:
                    hit_pos = (bx - paddle_x) / paddle_w
                    offset = hit_pos * 2 - 1
                    dir_x = offset
                    dir_y = -1
                    length = (dir_x ** 2 + dir_y ** 2) ** 0.5
                    bdx = dir_x / length * ball_speed
                    bdy = dir_y / length * ball_speed
                    by = paddle_y - ball_r - 1

                for i in range(len(brick_list) - 1, -1, -1):
                    b = brick_list[i]
                    brect = b["rect"]
                    if ball_rect.colliderect(brect):
                        b_cx = brect.centerx
                        b_cy = brect.centery
                        dx_gap = (brect.width / 2 + ball_r) - abs(bx - b_cx)
                        dy_gap = (brect.height / 2 + ball_r) - abs(by - b_cy)
                        if dx_gap < dy_gap:
                            bdx = -bdx
                        else:
                            bdy = -bdy
                        brick_list.pop(i)
                        score += 10
                        break

                ball[0], ball[1], ball[2], ball[3] = bx, by, bdx, bdy

            ball_list = [b for b in ball_list if b[1] - ball_r < HEIGHT]

            if len(ball_list) == 0:
                lives -= 1
                if lives <= 0:
                    game_over = True
                else:
                    paddle_w = 180
                    reset_ball()
                    start = False

            for i in range(len(powerup_list) - 1, -1, -1):
                p = powerup_list[i]
                hit = False
                for ball in ball_list:
                    ball_rect = pygame.Rect(ball[0] - ball_r, ball[1] - ball_r,
                                            ball_r * 2, ball_r * 2)
                    if ball_rect.colliderect(p["rect"]):
                        hit = True
                        break
                if hit:
                    if p["type"] == "life":
                        lives += 1
                    elif p["type"] == "multiball":
                        for src in ball_list:
                            sx, sy, sdx, sdy = src
                            new_dx = ball_speed if sdx > 0 else -ball_speed
                            new_dy = -ball_speed
                            ball_list.append([sx, sy, new_dx, new_dy])
                            break
                    powerup_list.pop(i)

        if len(brick_list) == 0:
            win = True

    screen.fill(WHITE)

    if game_over:
        draw_text("游戏结束了", (220, 50, 50), HEIGHT // 2 - 40)
        draw_text(f"最终得分：{score}", DARK_TEXT, HEIGHT // 2 + 20)
    elif win:
        draw_text("恭喜通关！", GREEN, HEIGHT // 2 - 40)
        draw_text(f"最终得分：{score}", DARK_TEXT, HEIGHT // 2 + 20)
    else:
        pygame.draw.rect(screen, BLUE, paddle_rect)
        for ball in ball_list:
            pygame.draw.circle(screen, YELLOW, (int(ball[0]), int(ball[1])), ball_r)
        for b in brick_list:
            pygame.draw.rect(screen, b["color"], b["rect"])
            pygame.draw.rect(screen, BLACK, b["rect"], 4)
        for p in powerup_list:
            r = p["rect"]
            cx, cy = r.centerx, r.centery
            if p["type"] == "life":
                pygame.draw.circle(screen, RED_POWER, (cx, cy), 12)
            else:
                tri = [(cx, cy - 12), (cx - 11, cy + 9), (cx + 11, cy + 9)]
                pygame.draw.polygon(screen, GREEN, tri)
        info_text = font.render(f"生命：{lives}    分数：{score}", True, DARK_TEXT)
        screen.blit(info_text, (15, 12))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
