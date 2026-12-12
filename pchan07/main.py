import sys
import pygame
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, SAFE_ZONE_WIDTH,
    COLOR_SIDEWALK, COLOR_ROAD, COLOR_LINE, COLOR_WHITE, COLOR_TEXT, LANES
)
from entities import Cat, Vehicle

def create_vehicles():
    vehicles = []
    for lane in LANES:
        # 차량 길이가 최대 150px이므로 처음부터 겹치지 않도록 넉넉한 간격(380px)으로 배치
        vehicles.append(Vehicle(lane, 0))
        vehicles.append(Vehicle(lane, 380))
    return vehicles

def draw_background(screen):
    screen.fill(COLOR_ROAD)
    pygame.draw.rect(screen, COLOR_SIDEWALK, (0, 0, SAFE_ZONE_WIDTH, SCREEN_HEIGHT))
    pygame.draw.rect(screen, COLOR_SIDEWALK, (SCREEN_WIDTH - SAFE_ZONE_WIDTH, 0, SAFE_ZONE_WIDTH, SCREEN_HEIGHT))

    for lane in LANES[:-1]:
        line_x = lane["x"] + lane["width"] + 10
        for y in range(0, SCREEN_HEIGHT, 40):
            pygame.draw.line(screen, COLOR_LINE, (line_x, y), (line_x, y + 20), 2)

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Cat Crosswalk - Open Source SW Term Project")
    clock = pygame.time.Clock()

    font_main = pygame.font.SysFont("arial", 28, bold=True)
    font_sub = pygame.font.SysFont("arial", 20)

    cat = Cat()
    vehicles = create_vehicles()
    start_ticks = pygame.time.get_ticks()
    game_state = "PLAYING"
    clear_time = 0.0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                if game_state in ("WIN", "GAME_OVER"):
                    cat.reset()
                    vehicles = create_vehicles()
                    start_ticks = pygame.time.get_ticks()
                    game_state = "PLAYING"

        if game_state == "PLAYING":
            keys = pygame.key.get_pressed()
            cat.move(keys)

            for v in vehicles:
                v.update()
                if cat.rect.inflate(-6, -6).colliderect(v.rect):
                    game_state = "GAME_OVER"

            if cat.rect.right >= SCREEN_WIDTH - SAFE_ZONE_WIDTH + 15:
                clear_time = (pygame.time.get_ticks() - start_ticks) / 1000.0
                game_state = "WIN"

        draw_background(screen)
        for v in vehicles:
            v.draw(screen)
        cat.draw(screen)

        start_label = font_sub.render("START", True, COLOR_TEXT)
        goal_label = font_sub.render("GOAL", True, COLOR_TEXT)
        screen.blit(start_label, (22, 20))
        screen.blit(goal_label, (SCREEN_WIDTH - SAFE_ZONE_WIDTH + 28, 20))

        if game_state == "PLAYING":
            elapsed = (pygame.time.get_ticks() - start_ticks) / 1000.0
            timer_text = font_main.render(f"Time: {elapsed:.2f}s", True, COLOR_WHITE)
            screen.blit(timer_text, (SCREEN_WIDTH // 2 - 75, 15))

        elif game_state == "GAME_OVER":
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            msg = font_main.render("GAME OVER! Press 'R' to Retry", True, (255, 100, 100))
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, SCREEN_HEIGHT // 2 - 20))

        elif game_state == "WIN":
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))
            msg = font_main.render(f"CLEAR! Record: {clear_time:.2f}s (Press 'R' to Replay)", True, (120, 255, 150))
            screen.blit(msg, (SCREEN_WIDTH // 2 - msg.get_width() // 2, SCREEN_HEIGHT // 2 - 20))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()