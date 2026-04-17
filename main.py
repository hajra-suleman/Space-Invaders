import pygame
import random
import sys

from pygame import mixer

pygame.init()

# Create a screen
screen = pygame.display.set_mode((800, 600))

# Background
try:
    background = pygame.image.load('background.png')
except pygame.error as e:
    print(f"Could not load background image: {e}")
    background = None

# Sound initialization
mixer.init()  # Ensure mixer is initialized

# Background sound
try:
    mixer.music.load('background.wav')
    mixer.music.play(-1)  # -1 makes it loop indefinitely
except pygame.error as e:
    print(f"Could not load background music: {e}")

# Load sound effects
try:
    laser_sound = mixer.Sound('laser.wav')
except pygame.error as e:
    print(f"Could not load laser sound: {e}")
    laser_sound = None

try:
    explosion_sound = mixer.Sound('explosion.wav')
except pygame.error as e:
    print(f"Could not load explosion sound: {e}")
    explosion_sound = None

# Caption and Icon
pygame.display.set_caption("Space Invaders")
clock = pygame.time.Clock()

try:
    icon = pygame.image.load("player.png")
    pygame.display.set_icon(icon)
except pygame.error as e:
    print(f"Could not load icon: {e}")

# Player
try:
    PlayerImg = pygame.image.load("player.png")
except pygame.error as e:
    print(f"Could not load player image: {e}")
    PlayerImg = pygame.Surface((50, 50))  # Fallback if image fails
    PlayerImg.fill((0, 255, 0))  # Green square as placeholder

playerx = 370
playery = 480
playerx_change = 0
player_speed = 3.0

# Enemy
try:
    enemyImg = pygame.image.load("enemy.png")
except pygame.error as e:
    print(f"Could not load enemy image: {e}")
    enemyImg = pygame.Surface((50, 50))  # Fallback if image fails
    enemyImg.fill((255, 0, 0))  # Red square as placeholder

# Initialize multiple enemies
num_enemies = 6
enemies = []
for i in range(num_enemies):
    enemies.append({
        'x': random.randint(0, 736),
        'y': random.randint(50, 150),
        'x_change': 1.5 * (1 if random.random() < 0.5 else -1),  # Random initial direction
        'y_change': 40,
        'speed': 1.5
    })

enemy_speed_increase = 0.1

# Bullet
try:
    bulletImg = pygame.image.load("bullet.png")
except pygame.error as e:
    print(f"Could not load bullet image: {e}")
    bulletImg = pygame.Surface((10, 20))  # Smaller fallback size
    bulletImg.fill((255, 255, 0))  # Yellow square as placeholder

bullet_state = "ready"  # ready - can't see bullet, fire - bullet is moving
bulletx = 0
bullety = 480
bullety_change = 10  # Bullet speed


def player(x, y):
    screen.blit(PlayerImg, (x, y))


def enemy(x, y):
    screen.blit(enemyImg, (x, y))


def fire_bullet(x, y):
    global bullet_state
    bullet_state = "fire"
    screen.blit(bulletImg, (x + 16, y + 10))  # Center bullet on player
    if laser_sound:
        laser_sound.play()


def is_collision(enemyx, enemyy, bulletx, bullety):
    distance = ((enemyx - bulletx) ** 2 + (enemyy - bullety) ** 2) ** 0.5
    return distance < 27  # Collision distance threshold


# Game Loop
running = True
game_over = False
score = 0
font = pygame.font.SysFont(None, 32)

while running:
    # Background
    if background:
        screen.blit(background, (0, 0))
    else:
        screen.fill((0, 0, 153))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                playerx_change = -player_speed
            if event.key == pygame.K_RIGHT:
                playerx_change = player_speed
            if event.key == pygame.K_SPACE:
                if bullet_state == "ready" and not game_over:
                    bulletx = playerx  # Set bullet starting position
                    fire_bullet(bulletx, bullety)
            if event.key == pygame.K_SPACE and game_over:
                # Reset game
                game_over = False
                playerx = 370
                enemies = []
                for i in range(num_enemies):
                    enemies.append({
                        'x': random.randint(0, 736),
                        'y': random.randint(50, 150),
                        'x_change': 1.5 * (1 if random.random() < 0.5 else -1),
                        'y_change': 40,
                        'speed': 1.5
                    })
                score = 0

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT or event.key == pygame.K_RIGHT:
                playerx_change = 0

    # Update player position
    playerx += playerx_change

    # Bullet movement
    if bullet_state == "fire":
        fire_bullet(bulletx, bullety)
        bullety -= bullety_change
        if bullety <= 0:
            bullet_state = "ready"
            bullety = 480

    # Only update enemies if game isn't over
    if not game_over:
        for enemy_data in enemies[:]:
            # Update enemy position
            enemy_data['x'] += enemy_data['x_change']

            # Enemy boundary checking
            if enemy_data['x'] <= 0:
                enemy_data['x_change'] = enemy_data['speed'] + enemy_speed_increase
                enemy_data['y'] += enemy_data['y_change']
            elif enemy_data['x'] >= 736:
                enemy_data['x_change'] = -(enemy_data['speed'] + enemy_speed_increase)
                enemy_data['y'] += enemy_data['y_change']

            # Collision detection
            if is_collision(enemy_data['x'], enemy_data['y'], bulletx, bullety):
                if explosion_sound:
                    explosion_sound.play()
                bullet_state = "ready"
                bullety = 480
                enemies.remove(enemy_data)
                # Add a new enemy to maintain the count
                if len(enemies) < num_enemies:
                    enemies.append({
                        'x': random.randint(0, 736),
                        'y': random.randint(50, 150),
                        'x_change': (enemy_data['speed'] + enemy_speed_increase) * (1 if random.random() < 0.5 else -1),
                        'y_change': 40,
                        'speed': enemy_data['speed'] + enemy_speed_increase
                    })
                score += 1

            # Enemy reached player
            if enemy_data['y'] >= playery - 50:
                game_over = True

    # Player boundary checking
    if playerx <= 0:
        playerx = 0
    elif playerx >= 750:
        playerx = 750

    # Draw player, enemies, and score
    player(playerx, playery)
    if not game_over:
        for enemy_data in enemies:
            enemy(enemy_data['x'], enemy_data['y'])

    # Display score
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))

    # Game over message
    if game_over:
        game_over_text = font.render("GAME OVER", True, (255, 0, 0))
        screen.blit(game_over_text,
                    (800 // 2 - game_over_text.get_width() // 2, 600 // 2 - game_over_text.get_height() // 2))
        restart_text = font.render("Press SPACE to restart", True, (255, 255, 255))
        screen.blit(restart_text, (800 // 2 - restart_text.get_width() // 2, 600 // 2 + 50))

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()
