import pygame
import neat
import os
import math
import pickle
import sys
import random

# Constants
WIDTH, HEIGHT = 800, 600
PADDLE_WIDTH, PADDLE_HEIGHT = 10, 100
BALL_RADIUS = 8
BASE_BALL_SPEED = 5
MAX_BALL_SPEED = 10
PADDLE_SPEED = 8

class Paddle:
    def __init__(self, x):
        self.x = x
        self.y = HEIGHT // 2
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.vy = 0

    def rect(self):
        return pygame.Rect(self.x - self.width//2, self.y - self.height//2, self.width, self.height)

    def move(self):
        self.y += self.vy
        half_h = self.height // 2
        if self.y < half_h:
            self.y = half_h
        elif self.y > HEIGHT - half_h:
            self.y = HEIGHT - half_h

class Ball:
    def __init__(self, left_paddle, right_paddle):
        self.left_paddle = left_paddle
        self.right_paddle = right_paddle
        self.reset()

    def reset(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        angle = random.uniform(-math.pi/4, math.pi/4)
        side = random.choice([-1, 1])
        speed = BASE_BALL_SPEED
        self.vx = side * speed * math.cos(angle)
        self.vy = speed * math.sin(angle)
        self.prev_x = self.x
        self.prev_y = self.y

    def move(self):
        self.prev_x = self.x
        self.prev_y = self.y
        self.x += self.vx
        self.y += self.vy
        if self.y <= BALL_RADIUS:
            self.y = BALL_RADIUS
            self.vy = -self.vy
        elif self.y >= HEIGHT - BALL_RADIUS:
            self.y = HEIGHT - BALL_RADIUS
            self.vy = -self.vy

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Play Pong")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 20)

    # Load NEAT config
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "neat-config.txt")
    config = neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        config_path
    )

    # Load best genome from pickle
    with open("best_genome.pkl", "rb") as f:
        genome = pickle.load(f)

    net = neat.nn.FeedForwardNetwork.create(genome, config)

    # Create paddles
    player_paddle = Paddle(PADDLE_WIDTH//2 + 20)          # Left side controlled by player
    ai_paddle = Paddle(WIDTH - (PADDLE_WIDTH//2) - 20)    # Right side controlled by AI

    ball = Ball(player_paddle, ai_paddle)

    running = True
    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Player control (W/S keys)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            player_paddle.vy = -PADDLE_SPEED
        elif keys[pygame.K_s]:
            player_paddle.vy = PADDLE_SPEED
        else:
            player_paddle.vy = 0

        player_paddle.move()

        # AI control inputs
        ai_inputs = [
            ai_paddle.y / HEIGHT,
            ball.x / WIDTH,
            ball.y / HEIGHT,
            ball.vx / MAX_BALL_SPEED,
            ball.vy / MAX_BALL_SPEED,
            (ball.y - ai_paddle.y) / HEIGHT
        ]
        ai_output = net.activate(ai_inputs)
        ai_decision = ai_output.index(max(ai_output))
        if ai_decision == 0:
            ai_paddle.vy = -PADDLE_SPEED
        elif ai_decision == 1:
            ai_paddle.vy = 0
        else:
            ai_paddle.vy = PADDLE_SPEED
        ai_paddle.move()

        ball.move()

        # Collision left paddle (player) with swept check
        if ball.vx < 0:
            if (ball.prev_x - BALL_RADIUS > player_paddle.x + player_paddle.width/2 and
                ball.x - BALL_RADIUS <= player_paddle.x + player_paddle.width/2):

                # Interpolate y position at paddle plane
                ratio = ((player_paddle.x + player_paddle.width/2 + BALL_RADIUS) - ball.prev_x) / (ball.x - ball.prev_x)
                y_at_paddle = ball.prev_y + (ball.y - ball.prev_y) * ratio

                if player_paddle.rect().top <= y_at_paddle <= player_paddle.rect().bottom:
                    ball.x = player_paddle.x + player_paddle.width/2 + BALL_RADIUS
                    ball.vx = -ball.vx * 1.05
                    offset = (y_at_paddle - player_paddle.y) / (player_paddle.height / 2)
                    ball.vy += offset * 1.5
                else:
                    ball.reset()

        # Collision right paddle (AI) with swept check
        if ball.vx > 0:
            if (ball.prev_x + BALL_RADIUS < ai_paddle.x - ai_paddle.width/2 and
                ball.x + BALL_RADIUS >= ai_paddle.x - ai_paddle.width/2):

                ratio = ((ai_paddle.x - ai_paddle.width/2 - BALL_RADIUS) - ball.prev_x) / (ball.x - ball.prev_x)
                y_at_paddle = ball.prev_y + (ball.y - ball.prev_y) * ratio

                if ai_paddle.rect().top <= y_at_paddle <= ai_paddle.rect().bottom:
                    ball.x = ai_paddle.x - ai_paddle.width/2 - BALL_RADIUS
                    ball.vx = -ball.vx * 1.05
                    offset = (y_at_paddle - ai_paddle.y) / (ai_paddle.height / 2)
                    ball.vy += offset * 1.5
                else:
                    ball.reset()

        # Drawing
        screen.fill((20, 20, 20))
        pygame.draw.rect(screen, (50, 150, 255), player_paddle.rect())
        pygame.draw.rect(screen, (255, 150, 50), ai_paddle.rect())
        pygame.draw.circle(screen, (255, 230, 80), (int(ball.x), int(ball.y)), BALL_RADIUS)

        info_text = font.render("W/S to move left paddle.", True, (200, 200, 200))
        screen.blit(info_text, (10, 10))

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)

if __name__ == "__main__":
    main()
