import pygame
import neat
import os
import random
import math
import sys
import pickle

# Constants
WIDTH, HEIGHT = 800, 600
PADDLE_WIDTH, PADDLE_HEIGHT = 10, 70
BALL_RADIUS = 8
BASE_BALL_SPEED = 5
MAX_BALL_SPEED = 10
PADDLE_SPEED = 8
MAX_HITS = 1000
MAX_FRAMES = 150000

class Paddle:
    def __init__(self, x, genome, net):
        self.x = x
        self.y = HEIGHT // 2
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.genome = genome
        self.net = net
        self.vy = 0
        self.active = True
        self.hit_count = 0
        self.frames_since_hit = 0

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

# def eval_genomes(genomes, config):
#     pygame.init()
#     screen = pygame.display.set_mode((WIDTH, HEIGHT))
#     pygame.display.set_caption("NEAT Pong Improved")
#     clock = pygame.time.Clock()
#     font = pygame.font.SysFont("Arial", 20)

#     paddles = []
#     for genome_id, genome in genomes:
#         genome.fitness = 0.0
#         net = neat.nn.FeedForwardNetwork.create(genome, config)
#         x_pos = PADDLE_WIDTH//2 + 20 if len(paddles) % 2 == 0 else WIDTH - (PADDLE_WIDTH//2) - 20
#         paddles.append(Paddle(x_pos, genome, net))

#     pairs = [(paddles[i], paddles[i+1]) for i in range(0, len(paddles) - 1, 2)]
#     balls = [Ball(left, right) for left, right in pairs]

#     running = True
#     frame_count = 0

#     while running and frame_count < MAX_FRAMES:
#         frame_count += 1
#         clock.tick(60)

#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit(0)

#         screen.fill((20, 20, 20))
#         active_pairs = 0

#         for i, (left_paddle, right_paddle) in enumerate(pairs):
#             ball = balls[i]
#             if not (left_paddle.active and right_paddle.active):
#                 continue
#             active_pairs += 1

#             # Left paddle network decision
#             left_inputs = [
#                 left_paddle.y / HEIGHT,
#                 ball.x / WIDTH,
#                 ball.y / HEIGHT,
#                 ball.vx / MAX_BALL_SPEED,
#                 ball.vy / MAX_BALL_SPEED,
#                 (ball.y - left_paddle.y) / HEIGHT
#             ]
#             left_output = left_paddle.net.activate(left_inputs)
#             left_decision = left_output.index(max(left_output))
#             if left_decision == 0:
#                 left_paddle.vy = -PADDLE_SPEED
#             elif left_decision == 1:
#                 left_paddle.vy = 0
#             else:
#                 left_paddle.vy = PADDLE_SPEED
#             left_paddle.move()

#             # Right paddle network decision
#             right_inputs = [
#                 right_paddle.y / HEIGHT,
#                 ball.x / WIDTH,
#                 ball.y / HEIGHT,
#                 ball.vx / MAX_BALL_SPEED,
#                 ball.vy / MAX_BALL_SPEED,
#                 (ball.y - right_paddle.y) / HEIGHT
#             ]
#             right_output = right_paddle.net.activate(right_inputs)
#             right_decision = right_output.index(max(right_output))
#             if right_decision == 0:
#                 right_paddle.vy = -PADDLE_SPEED
#             elif right_decision == 1:
#                 right_paddle.vy = 0
#             else:
#                 right_paddle.vy = PADDLE_SPEED
#             right_paddle.move()

#             ball.move()

#             # Swept collision check - Left paddle
#             if ball.vx < 0:
#                 paddle_x = left_paddle.x + left_paddle.width/2
#                 if (ball.prev_x - BALL_RADIUS > paddle_x and ball.x - BALL_RADIUS <= paddle_x):
#                     # Interpolate y at paddle's x
#                     ratio = ((paddle_x + BALL_RADIUS) - ball.prev_x) / (ball.x - ball.prev_x)
#                     y_at_paddle = ball.prev_y + (ball.y - ball.prev_y) * ratio

#                     if left_paddle.rect().top <= y_at_paddle <= left_paddle.rect().bottom:
#                         ball.x = paddle_x + BALL_RADIUS
#                         ball.vx = -ball.vx * 1.05
#                         offset = (y_at_paddle - left_paddle.y) / (left_paddle.height / 2)
#                         ball.vy += offset * 1.5

#                         left_paddle.hit_count += 1
#                         left_paddle.genome.fitness += 5.0
#                         left_paddle.frames_since_hit = 0
#                     else:
#                         left_paddle.active = False
#                         left_paddle.genome.fitness -= 10.0

#             # Swept collision check - Right paddle
#             if ball.vx > 0:
#                 paddle_x = right_paddle.x - right_paddle.width/2
#                 if (ball.prev_x + BALL_RADIUS < paddle_x and ball.x + BALL_RADIUS >= paddle_x):
#                     ratio = ((paddle_x - BALL_RADIUS) - ball.prev_x) / (ball.x - ball.prev_x)
#                     y_at_paddle = ball.prev_y + (ball.y - ball.prev_y) * ratio

#                     if right_paddle.rect().top <= y_at_paddle <= right_paddle.rect().bottom:
#                         ball.x = paddle_x - BALL_RADIUS
#                         ball.vx = -ball.vx * 1.05
#                         offset = (y_at_paddle - right_paddle.y) / (right_paddle.height / 2)
#                         ball.vy += offset * 1.5

#                         right_paddle.hit_count += 1
#                         right_paddle.genome.fitness += 5.0
#                         right_paddle.frames_since_hit = 0
#                     else:
#                         right_paddle.active = False
#                         right_paddle.genome.fitness -= 10.0

#             # Penalize inactivity and reward survival
#             for paddle in [left_paddle, right_paddle]:
#                 paddle.frames_since_hit += 1
#                 if paddle.vy == 0:
#                     paddle.genome.fitness -= 0.001
#                 else:
#                     paddle.genome.fitness += 0.01

#                 paddle.genome.fitness += 0.05

#                 if paddle.hit_count >= MAX_HITS:
#                     paddle.active = False

#             # Reset ball and penalize if out of bounds
#             if ball.x < 0 or ball.x > WIDTH:
#                 ball.reset()
#                 left_paddle.hit_count = 0
#                 right_paddle.hit_count = 0
#                 left_paddle.genome.fitness -= 5.0
#                 right_paddle.genome.fitness -= 5.0

#             # Draw paddles and ball
#             left_color = (50, 150, 255) if left_paddle.active else (100, 100, 100)
#             right_color = (255, 150, 50) if right_paddle.active else (100, 100, 100)

#             pygame.draw.rect(screen, left_color, left_paddle.rect())
#             pygame.draw.rect(screen, right_color, right_paddle.rect())
#             pygame.draw.circle(screen, (255, 230, 80), (int(ball.x), int(ball.y)), BALL_RADIUS)

#         info_text = font.render(f"Active pairs: {active_pairs}", True, (200, 200, 200))
#         screen.blit(info_text, (10, 10))

#         pygame.display.flip()

#         if active_pairs == 0:
#             break

#     pygame.quit()
def eval_genomes(genomes, config):
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("NEAT Pong Offensive Training")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 20)

    paddles = []
    for genome_id, genome in genomes:
        genome.fitness = 0.0
        net = neat.nn.FeedForwardNetwork.create(genome, config)
        x_pos = PADDLE_WIDTH//2 + 20 if len(paddles) % 2 == 0 else WIDTH - (PADDLE_WIDTH//2) - 20
        paddles.append(Paddle(x_pos, genome, net))

    pairs = [(paddles[i], paddles[i+1]) for i in range(0, len(paddles) - 1, 2)]
    balls = [Ball(left, right) for left, right in pairs]

    running = True
    frame_count = 0

    while running and frame_count < MAX_FRAMES:
        frame_count += 1
        clock.tick(600)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

        screen.fill((20, 20, 20))
        active_pairs = 0

        for i, (left_paddle, right_paddle) in enumerate(pairs):
            ball = balls[i]
            if not (left_paddle.active and right_paddle.active):
                continue
            active_pairs += 1

            # Left paddle network decision
            left_inputs = [
                left_paddle.y / HEIGHT,
                ball.x / WIDTH,
                ball.y / HEIGHT,
                ball.vx / MAX_BALL_SPEED,
                ball.vy / MAX_BALL_SPEED,
                (ball.y - left_paddle.y) / HEIGHT
            ]
            left_output = left_paddle.net.activate(left_inputs)
            left_decision = left_output.index(max(left_output))
            if left_decision == 0:
                left_paddle.vy = -PADDLE_SPEED
            elif left_decision == 1:
                left_paddle.vy = 0
            else:
                left_paddle.vy = PADDLE_SPEED
            left_paddle.move()

            # Right paddle network decision
            right_inputs = [
                right_paddle.y / HEIGHT,
                ball.x / WIDTH,
                ball.y / HEIGHT,
                ball.vx / MAX_BALL_SPEED,
                ball.vy / MAX_BALL_SPEED,
                (ball.y - right_paddle.y) / HEIGHT
            ]
            right_output = right_paddle.net.activate(right_inputs)
            right_decision = right_output.index(max(right_output))
            if right_decision == 0:
                right_paddle.vy = -PADDLE_SPEED
            elif right_decision == 1:
                right_paddle.vy = 0
            else:
                right_paddle.vy = PADDLE_SPEED
            right_paddle.move()

            ball.move()

            # Swept collision check - Left paddle
            if ball.vx < 0:
                paddle_x = left_paddle.x + left_paddle.width/2
                if (ball.prev_x - BALL_RADIUS > paddle_x and ball.x - BALL_RADIUS <= paddle_x):
                    ratio = ((paddle_x + BALL_RADIUS) - ball.prev_x) / (ball.x - ball.prev_x)
                    y_at_paddle = ball.prev_y + (ball.y - ball.prev_y) * ratio

                    if left_paddle.rect().top <= y_at_paddle <= left_paddle.rect().bottom:
                        ball.x = paddle_x + BALL_RADIUS
                        # Check if ball velocity will be directed towards opponent (to right)
                        prev_vx = ball.vx
                        ball.vx = -ball.vx * 1.05
                        offset = (y_at_paddle - left_paddle.y) / (left_paddle.height / 2)
                        ball.vy += offset * 1.5

                        # Reward paddle for hitting ball and increasing speed
                        left_paddle.hit_count += 1
                        left_paddle.genome.fitness += 5.0
                        # Additional reward if ball now moves towards right (opponent)
                        if ball.vx > 0 and abs(ball.vx) > abs(prev_vx):
                            left_paddle.genome.fitness += 3.0

                        left_paddle.frames_since_hit = 0
                    else:
                        left_paddle.active = False
                        left_paddle.genome.fitness -= 10.0

            # Swept collision check - Right paddle
            if ball.vx > 0:
                paddle_x = right_paddle.x - right_paddle.width/2
                if (ball.prev_x + BALL_RADIUS < paddle_x and ball.x + BALL_RADIUS >= paddle_x):
                    ratio = ((paddle_x - BALL_RADIUS) - ball.prev_x) / (ball.x - ball.prev_x)
                    y_at_paddle = ball.prev_y + (ball.y - ball.prev_y) * ratio

                    if right_paddle.rect().top <= y_at_paddle <= right_paddle.rect().bottom:
                        ball.x = paddle_x - BALL_RADIUS
                        prev_vx = ball.vx
                        ball.vx = -ball.vx * 1.05
                        offset = (y_at_paddle - right_paddle.y) / (right_paddle.height / 2)
                        ball.vy += offset * 1.5

                        right_paddle.hit_count += 1
                        right_paddle.genome.fitness += 5.0
                        if ball.vx < 0 and abs(ball.vx) > abs(prev_vx):
                            right_paddle.genome.fitness += 3.0

                        right_paddle.frames_since_hit = 0
                    else:
                        right_paddle.active = False
                        right_paddle.genome.fitness -= 10.0

            # Penalize inactivity and reward survival and movement
            for paddle in [left_paddle, right_paddle]:
                paddle.frames_since_hit += 1
                if paddle.vy == 0:
                    paddle.genome.fitness -= 0.001
                else:
                    paddle.genome.fitness += 0.01

                paddle.genome.fitness += 0.05

                if paddle.hit_count >= MAX_HITS:
                    paddle.active = False

            # If ball goes off screen, reward scorer and penalize opponent
            if ball.x < 0:
                # Right paddle scored
                right_paddle.genome.fitness += 50.0
                left_paddle.genome.fitness -= 30.0

                ball.reset()
                left_paddle.hit_count = 0
                right_paddle.hit_count = 0

            elif ball.x > WIDTH:
                # Left paddle scored
                left_paddle.genome.fitness += 50.0
                right_paddle.genome.fitness -= 30.0

                ball.reset()
                left_paddle.hit_count = 0
                right_paddle.hit_count = 0

            # Draw paddles and ball
            left_color = (50, 150, 255) if left_paddle.active else (100, 100, 100)
            right_color = (255, 150, 50) if right_paddle.active else (100, 100, 100)

            pygame.draw.rect(screen, left_color, left_paddle.rect())
            pygame.draw.rect(screen, right_color, right_paddle.rect())
            pygame.draw.circle(screen, (255, 230, 80), (int(ball.x), int(ball.y)), BALL_RADIUS)

        info_text = font.render(f"Active pairs: {active_pairs}", True, (200, 200, 200))
        screen.blit(info_text, (10, 10))

        pygame.display.flip()

        if active_pairs == 0:
            break

    pygame.quit()


def run(config_file, checkpoint=None):
    config = neat.Config(
        neat.DefaultGenome,
        neat.DefaultReproduction,
        neat.DefaultSpeciesSet,
        neat.DefaultStagnation,
        config_file
    )

    if checkpoint and os.path.exists(checkpoint):
        pop = neat.Checkpointer.restore_checkpoint(checkpoint)
        print(f"Loaded population from checkpoint: {checkpoint}")
    else:
        pop = neat.Population(config)
        print("Started new population")

    pop.add_reporter(neat.StdOutReporter(True))
    pop.add_reporter(neat.StatisticsReporter())
    pop.add_reporter(neat.Checkpointer(5))

    winner = pop.run(eval_genomes, 100)

    with open("best_genome.pkl", "wb") as f:
        pickle.dump(winner, f)
    print("Saved best genome to best_genome.pkl")

if __name__ == "__main__":
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "neat-config.txt")

    # To resume from a checkpoint, set this path; else None
    # checkpoint_path = None  # e.g. os.path.join(local_dir, "neat-checkpoint-574")
    checkpoint_path = os.path.join(local_dir, "neat-checkpoint-669")  # Or None to start fresh

    run(config_path, checkpoint=checkpoint_path)
