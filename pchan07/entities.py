import pygame
import random
import math
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, SAFE_ZONE_WIDTH,
    COLOR_CAT, COLOR_BLACK, COLOR_WHITE, VEHICLE_TYPES
)

class Cat:
    def __init__(self):
        self.size = 28
        self.speed = 2.5  # 미세 조정을 위한 최적 속도
        self.reset()
        
        # 애니메이션 관련 변수
        self.walk_timer = 0
        self.is_moving = False
        self.frame = 0  # 0 or 1 (두 프레임 교차)

    def reset(self):
        self.rect = pygame.Rect(
            SAFE_ZONE_WIDTH // 2 - self.size // 2,
            SCREEN_HEIGHT // 2 - self.size // 2,
            self.size,
            self.size
        )
        self.walk_timer = 0
        self.is_moving = False
        self.frame = 0

    def move(self, keys):
        self.is_moving = False
        if keys[pygame.K_LEFT]:
            self.rect.x -= self.speed
            self.is_moving = True
        if keys[pygame.K_RIGHT]:
            self.rect.x += self.speed
            self.is_moving = True

        self.rect.x = max(0, min(SCREEN_WIDTH - self.size, self.rect.x))

        # 움직일 때 타이머를 올려 프레임을 0과 1로 번갈아 전환 (약 0.15초 간격)
        if self.is_moving:
            self.walk_timer += 1
            if self.walk_timer >= 10:  # 프레임 전환 속도
                self.frame = 1 - self.frame
                self.walk_timer = 0
        else:
            self.frame = 0  # 멈췄을 때는 기본 프레임

    def draw(self, screen):
        x, y, w, h = self.rect
        
        # 1. 꼬리 애니메이션 (프레임에 따라 왼쪽/오른쪽으로 흔들림)
        tail_offset = -3 if self.frame == 0 else 3
        pygame.draw.polygon(screen, COLOR_CAT, [
            (x + 4, y + h - 2),
            (x - 2 + tail_offset, y + h + 6),
            (x + 10, y + h - 2)
        ])
        
        # 2. 발 씰룩이기 (움직일 때 프레임 0 vs 1에 따라 앞발/뒷발 교차 애니메이션)
        paw_color = (245, 145, 45)
        if self.is_moving:
            if self.frame == 0:
                # 프레임 0: 왼쪽 발 앞으로, 오른쪽 발 뒤로
                pygame.draw.circle(screen, paw_color, (x + 6, y - 2), 3)
                pygame.draw.circle(screen, paw_color, (x + w - 4, y + 2), 3)
                pygame.draw.circle(screen, paw_color, (x + 4, y + h), 3)
                pygame.draw.circle(screen, paw_color, (x + w - 6, y + h - 3), 3)
            else:
                # 프레임 1: 오른쪽 발 앞으로, 왼쪽 발 뒤로
                pygame.draw.circle(screen, paw_color, (x + 4, y + 2), 3)
                pygame.draw.circle(screen, paw_color, (x + w - 6, y - 2), 3)
                pygame.draw.circle(screen, paw_color, (x + 6, y + h - 3), 3)
                pygame.draw.circle(screen, paw_color, (x + w - 4, y + h), 3)
        else:
            # 정지 상태: 얌전한 식빵 자세 (둥근 발)
            pygame.draw.circle(screen, paw_color, (x + 5, y + 1), 3)
            pygame.draw.circle(screen, paw_color, (x + w - 5, y + 1), 3)
            pygame.draw.circle(screen, paw_color, (x + 5, y + h - 2), 3)
            pygame.draw.circle(screen, paw_color, (x + w - 5, y + h - 2), 3)

        # 3. 고양이 몸통 (치즈 고양이 식빵형)
        # 프레임에 따라 몸이 미세하게 위아래로 들썩임 (호흡 애니메이션 효과)
        bounce = -1 if (self.is_moving and self.frame == 1) else 0
        body_rect = pygame.Rect(x, y + bounce, w, h)
        pygame.draw.rect(screen, COLOR_CAT, body_rect, border_radius=10)
        
        # 등 줄무늬 (태비 무늬)
        stripe_color = (220, 130, 30)
        pygame.draw.line(screen, stripe_color, (x + 4, y + bounce + 12), (x + 10, y + bounce + 12), 2)
        pygame.draw.line(screen, stripe_color, (x + 4, y + bounce + 18), (x + 10, y + bounce + 18), 2)
        pygame.draw.line(screen, stripe_color, (x + w - 4, y + bounce + 12), (x + w - 10, y + bounce + 12), 2)
        pygame.draw.line(screen, stripe_color, (x + w - 4, y + bounce + 18), (x + w - 10, y + bounce + 18), 2)

        # 4. 귀
        pygame.draw.polygon(screen, COLOR_CAT, [(x + 3, y + bounce + 5), (x + 1, y + bounce - 6), (x + 11, y + bounce + 2)])
        pygame.draw.polygon(screen, COLOR_CAT, [(x + w - 3, y + bounce + 5), (x + w - 1, y + bounce - 6), (x + w - 11, y + bounce + 2)])
        # 귀 핑크색 안쪽
        pygame.draw.polygon(screen, (255, 190, 190), [(x + 4, y + bounce + 3), (x + 3, y + bounce - 3), (x + 9, y + bounce + 2)])
        pygame.draw.polygon(screen, (255, 190, 190), [(x + w - 4, y + bounce + 3), (x + w - 3, y + bounce - 3), (x + w - 9, y + bounce + 2)])

        # 5. 눈, 코, 수염
        pygame.draw.circle(screen, COLOR_BLACK, (x + 8, y + bounce + 11), 2)
        pygame.draw.circle(screen, COLOR_BLACK, (x + w - 8, y + bounce + 11), 2)
        pygame.draw.circle(screen, (255, 120, 140), (x + w // 2, y + bounce + 16), 2)
        # 수염
        pygame.draw.line(screen, COLOR_BLACK, (x + 2, y + bounce + 15), (x - 3, y + bounce + 14), 1)
        pygame.draw.line(screen, COLOR_BLACK, (x + 2, y + bounce + 17), (x - 3, y + bounce + 18), 1)
        pygame.draw.line(screen, COLOR_BLACK, (x + w - 2, y + bounce + 15), (x + w + 3, y + bounce + 14), 1)
        pygame.draw.line(screen, COLOR_BLACK, (x + w - 2, y + bounce + 17), (x + w + 3, y + bounce + 18), 1)


class Vehicle:
    def __init__(self, lane_info, start_y):
        self.width = 50
        self.speed = lane_info["speed"]
        self.x_pos = lane_info["x"] + (lane_info["width"] - self.width) // 2
        self.rect = pygame.Rect(self.x_pos, start_y, self.width, 80)
        self._randomize_appearance()

    def _randomize_appearance(self):
        v_type = random.choice(VEHICLE_TYPES)
        self.color = v_type["color"]
        old_y = self.rect.y
        self.height = v_type["height"]
        self.rect = pygame.Rect(self.x_pos, old_y, self.width, self.height)

    def update(self):
        self.rect.y += self.speed
        if self.speed > 0 and self.rect.top > SCREEN_HEIGHT:
            self._randomize_appearance()
            self.rect.bottom = -random.randint(30, 100)
        elif self.speed < 0 and self.rect.bottom < 0:
            self._randomize_appearance()
            self.rect.top = SCREEN_HEIGHT + random.randint(30, 100)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=8)
        windshield_h = 14
        if self.speed > 0:
            ws_rect = pygame.Rect(self.rect.x + 6, self.rect.bottom - 22, self.width - 12, windshield_h)
        else:
            ws_rect = pygame.Rect(self.rect.x + 6, self.rect.top + 8, self.width - 12, windshield_h)
        pygame.draw.rect(screen, COLOR_WHITE, ws_rect, border_radius=4)