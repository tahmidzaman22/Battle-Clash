from fileinput import filename

import pygame
import random  
import math
import json
import os

pygame.init()

# These values control the size of the window and the speed of the game.
screen_width = 1000
screen_height = 700
control_panel_height = 140
battlefield_height = screen_height - control_panel_height
frame_rate = 60
stats_file = "battle_clash_stats.json"

# Creates the main display window and the game clock.
# The clock is used later to keep the game running at a steady frame rate.
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Battle Clash")
clock = pygame.time.Clock()

# Colours are stored as RGB values so they can be reused throughout the game.
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREY = (180, 180, 180)
DARK_GREY = (45, 45, 45)
GREEN = (0, 190, 0)
RED = (220, 40, 40)
BLUE = (50, 120, 255)
PURPLE = (160, 50, 220)
YELLOW = (255, 220, 0)
ORANGE = (255, 150, 40)

# Fonts used for menu text, small labels and headings.
main_font = pygame.font.Font(None, 32)
small_text_font = pygame.font.Font(None, 24)
title_font = pygame.font.Font(None, 60)


def load_image(filename, size):
    # Try to load the image from the project folder.
    # convert_alpha() keeps transparent PNG backgrounds working correctly.
    try:
        image = pygame.image.load(filename).convert_alpha()
        return pygame.transform.scale(image, size)
    except Exception:
        # If an image is missing, this fallback makes a coloured box.
        # This prevents the whole game from crashing.
        image = pygame.Surface(size)
        image.fill((random.randint(80, 230), random.randint(80, 230), random.randint(80, 230)))
        pygame.draw.rect(image, BLACK, image.get_rect(), 2)
        return image


def draw_text(text, x, y, text_font=main_font, colour=WHITE):
    # Render text onto the screen at a chosen position.
    # This is reused for menus, labels, health values and scores.
    img = text_font.render(text, True, colour)
    screen.blit(img, (x, y))


def draw_button(text, x, y, w, h):
    # Draw a rectangular button and return its rectangle.
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(screen, DARK_GREY, rect)
    pygame.draw.rect(screen, WHITE, rect, 2)
    text_img = main_font.render(text, True, WHITE)
    screen.blit(text_img, text_img.get_rect(center=rect.center))
    return rect


arena_background = load_image("battle_background.png", (screen_width, screen_height))
# Opengameart.org. (2026). Site Blocked. [online] Available at: https://opengameart.org/content/backgrounds-3. [Accessed 23 Jun. 2026].
main_menu_background = load_image("BattleClash_menu.jpg", (screen_width, screen_height))
# Magnific.com. (2026). Available at: https://www.magnific.com/free-ai-image/apocalyptic-war-zone-landscape-with-destruction_94957986.htm#fromView=keyword&page=1&position=18&uuid=dc94a839-6932-428b-967b-f0d3f27b8c9c&query=Battle+background [Accessed 23 Jun. 2026].
castle_image = load_image("castle_new.png", (80, 80))
# Spring, S. (2019). The Castle of Kestrels. [online] OpenGameArt.org. Available at: https://opengameart.org/content/the-castle-of-kestrels [Accessed 23 Jun. 2026].


# This stores all values for each unit type.
# Keeping the stats here makes balancing the game easier because cost, speed,
# damage, health and range can be edited without changing the Unit class.
unit_information = {
    "soldier": {
        "cost": 3,
        "speed": 3,
        "damage": 6,
        "hp": 60,
        "range": 30,
        "attack_delay": 35,
        "ability": "Fast attack",
        "counter": "guardian",
        "image": load_image("soldier_new.png", (45, 45)),
        "card": load_image("soldier_new.png", (90, 90)),
        # gfx0 (2014). Viking Man. [online] OpenGameArt.org. Available at: https://opengameart.org/content/viking-man [Accessed 23 Jun. 2026].
    },
    "archer": {
        "cost": 5,
        "speed": 2,
        "damage": 5,
        "hp": 40,
        "range": 150,
        "attack_delay": 55,
        "ability": "Long range",
        "counter": "soldier",
        "image": load_image("archer_new.png", (45, 45)),
        "card": load_image("archer_new.png", (90, 90)),
        # LordNeo (2012). archer [Static] [64x64]. [online] OpenGameArt.org. Available at: https://opengameart.org/content/archer-static-64x64 [Accessed 23 Jun. 2026].
    },
    "guardian": {
        "cost": 7,
        "speed": 1,
        "damage": 7,
        "hp": 120,
        "range": 45,
        "attack_delay": 90,
        "ability": "Area damage",
        "counter": "archer",
        "image": load_image("guardian_new.png", (55, 55)),
        "card": load_image("guardian_new.png", (90, 90)),
        # ChiliGames (2016). Knight and knight animation. [online] OpenGameArt.org. Available at: https://opengameart.org/content/knight-and-knight-animation[Accessed 23 Jun. 2026].
    },
}

# List used for card display, keyboard selection and AI random choices.
available_units = ["soldier", "archer", "guardian"]
card_locations = [(110, screen_height - 110), (290, screen_height - 110), (470, screen_height - 110)]


def default_stats():
    # Default values are used when there is no existing JSON file
    # or if the JSON file cannot be read.
    return {
        "games_played": 0,
        "wins": 0,
        "losses": 0,
        "total_units_deployed": 0,
        "best_score": 0,
    }


def load_stats():
    # Load previous statistics from the local JSON file.
    # If the file does not exist, the game starts with default statistics.
    if os.path.exists(stats_file):
        try:
            with open(stats_file, "r") as file:
                return json.load(file)
        except Exception:
            return default_stats()
    return default_stats()


def save_stats():
    # Save the current statistics dictionary to the JSON file.
    # This keeps wins, losses and scores after the program closes.
    with open(stats_file, "w") as file:
        json.dump(game_statistics, file)


# Load statistics once when the program starts.
game_statistics = load_stats()


class DamageText:
    # DamageText creates the small red damage numbers that appear during attacks.
    # Each object moves upward and disappears after a short time.
    def __init__(self, x, y, value):
        self.x = x
        self.y = y
        self.value = value
        self.life = 40

    def update(self):
        self.y -= 1
        self.life -= 1

    def draw(self):
        draw_text("-" + str(self.value), self.x, self.y, small_text_font, RED)


class Particle:
    # Particle creates a small hit effect when a unit attacks.
    # The effect gives the game simple visual feedback during combat.
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.life = 25
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self):
        pygame.draw.circle(screen, ORANGE, (int(self.x), int(self.y)), 3)


class Tower:
    # Tower represents the defensive structures on each side of the battlefield.
    # Towers have health, range and damage, and they automatically attack enemies.
    def __init__(self, x, y, is_ai=False):
        self.rect = castle_image.get_rect(topleft=(x, y))
        self.max_hp = 300
        self.hp = self.max_hp
        self.damage = 4
        self.range = 220
        self.attack_timer = 0
        self.is_ai = is_ai

    def attack(self, enemies):
        # The tower only attacks when its attack timer has reached zero.
        # This stops towers from damaging enemies every single frame.
        if self.attack_timer > 0:
            self.attack_timer -= 1
            return

        # Check each enemy and calculate the distance between the tower and enemy.
        # math.hypot is used because units can move in both x and y directions.
        for enemy in enemies:
            distance = math.hypot(
                enemy.rect.centerx - self.rect.centerx,
                enemy.rect.centery - self.rect.centery
            )

            # If the enemy is inside the tower range, damage it and reset the timer.
            if distance <= self.range:
                enemy.hp -= self.damage
                damage_numbers.append(DamageText(enemy.rect.x, enemy.rect.y, self.damage))
                self.attack_timer = 50
                break

    def draw(self):
        # Draw the tower image, health bar and current health value.
        screen.blit(castle_image, self.rect)
        pygame.draw.rect(screen, RED, (self.rect.x, self.rect.y - 12, 80, 8))
        pygame.draw.rect(screen, GREEN, (self.rect.x, self.rect.y - 12, 80 * self.hp / self.max_hp, 8))
        draw_text(str(max(0, int(self.hp))), self.rect.x + 25, self.rect.y + 82, small_text_font, BLACK)


class Unit:
    # Unit represents all deployable characters, including soldiers, archers and guardians.
    # The same class is reused for both the player and AI by using the is_ai flag.
    def __init__(self, x, y, unit_type, is_ai=False):
        # A unit receives its stats from the unit_information.
        # This means different unit types can share the same movement and attack code.
        self.type = unit_type
        self.stats = unit_information[unit_type]
        self.image = self.stats["image"]
        self.rect = self.image.get_rect(center=(x, y))
        self.max_hp = self.stats["hp"]
        self.hp = self.max_hp
        self.attack_timer = 0
        self.is_ai = is_ai

    def find_target(self, possible_targets):
        # Find the nearest enemy unit or tower.
        # This gives each unit a simple target to move towards or attack.
        closest_target = None
        closest_distance = 999999

        for target in possible_targets:
            if target.hp > 0:
                distance = math.hypot(
                    target.rect.centerx - self.rect.centerx,
                    target.rect.centery - self.rect.centery
                )

                if distance < closest_distance:
                    closest_distance = distance
                    closest_target = target

        return closest_target

    def update(self, enemy_units, enemy_towers):
        # Update is called every frame during gameplay.
        # It controls the unit attack timer, target selection, movement and attacking.
        if self.attack_timer > 0:
            self.attack_timer -= 1

        # Units can target either enemy units or enemy towers.
        target = self.find_target(enemy_units + enemy_towers)

        if target is None:
            return

        distance = math.hypot(
            target.rect.centerx - self.rect.centerx,
            target.rect.centery - self.rect.centery
        )

        # If the target is outside attack range, the unit moves closer.
        # If the target is inside range, the unit attacks instead.
        if distance > self.stats["range"]:
            move_x = target.rect.centerx
            move_y = target.rect.centery

            # Bridge positions guide units through the two openings in the middle wall.
            # This prevents units from walking straight through the wall section.
            bridge_x = screen_width // 2
            bridge_top_y = 200
            bridge_bottom_y = 400

            if (self.rect.centerx < bridge_x < target.rect.centerx) or (
                    self.rect.centerx > bridge_x > target.rect.centerx):
                if abs(self.rect.centery - bridge_top_y) < abs(self.rect.centery - bridge_bottom_y):
                    move_x = bridge_x
                    move_y = bridge_top_y
                else:
                    move_x = bridge_x
                    move_y = bridge_bottom_y

            # Work out the direction from the unit to the movement target.
            # The x and y movement are scaled so the unit moves at its own speed.
            dx = move_x - self.rect.centerx
            dy = move_y - self.rect.centery
            move_distance = math.hypot(dx, dy)

            if move_distance != 0:
                self.rect.x += int(self.stats["speed"] * dx / move_distance)
                self.rect.y += int(self.stats["speed"] * dy / move_distance)
        else:
            self.attack(target)

    def attack(self, target):
        # Attack reduces the target health and starts the unit attack delay.
        # The delay gives each unit a different attack speed.
        if self.attack_timer > 0:
            return

        target.hp -= self.stats["damage"]
        self.attack_timer = self.stats["attack_delay"]
        damage_numbers.append(DamageText(target.rect.x, target.rect.y, self.stats["damage"]))

        # Create a few particles to make the hit easier to see on screen.
        for _ in range(6):
            hit_effects.append(Particle(target.rect.centerx, target.rect.centery))

        # Guardian has a special splash ability that also damages nearby enemies.
        if self.type == "guardian":
            all_enemies = player_units if self.is_ai else ai_units

            for enemy in all_enemies:
                if enemy != target:
                    distance = math.hypot(
                        enemy.rect.centerx - target.rect.centerx,
                        enemy.rect.centery - target.rect.centery
                    )

                    if distance < 55:
                        enemy.hp -= 1

    def draw(self):
        # Draws the unit image and its health bar.
        screen.blit(self.image, self.rect)
        pygame.draw.rect(screen, RED, (self.rect.x, self.rect.y - 8, 45, 5))
        pygame.draw.rect(screen, GREEN, (self.rect.x, self.rect.y - 8, 45 * self.hp / self.max_hp, 5))


# game_state decides which screen is currently shown.
# This is the main way the program switches between menu, gameplay and game over screens.
game_state = "menu"
selected_difficulty = "Medium"
ai_style = "Balanced"
game_winner = ""

# Player and AI resources start at the maximum value.
player_elixir = 10
ai_elixir = 10
player_score = 0
selected_unit = None

# Lists store the active objects currently in the match.
# Dead units and destroyed towers are removed from these lists during update_game().
player_units = []
ai_units = []
player_towers = []
ai_towers = []
damage_numbers = []
hit_effects = []

# This list stores the player's recent unit choices.
# The AI uses this to choose counter units and create simple adaptive behaviour.
player_unit_history = []
ai_spawn_timer = 0


def reset_game():
    # Reset all match values before a new game starts.
    # This clears units, restores elixir, recreates towers and chooses an AI style.
    global player_elixir, ai_elixir, player_score, selected_unit
    global player_units, ai_units, player_towers, ai_towers
    global damage_numbers, hit_effects, player_unit_history, ai_spawn_timer
    global game_winner, ai_style

    player_elixir = 10
    ai_elixir = 10
    player_score = 0
    selected_unit = None
    game_winner = ""
    ai_spawn_timer = 0
    player_unit_history = []

    player_units = []
    ai_units = []
    damage_numbers = []
    hit_effects = []

    player_towers = [Tower(60, 150), Tower(60, 430)]
    ai_towers = [Tower(screen_width - 140, 150, True), Tower(screen_width - 140, 430, True)]

    # The AI style changes each match so the opponent does not always behave the same way.
    ai_style = random.choice(["Aggressive", "Defensive", "Balanced"])


def finish_game(result):
    # Called when either all player towers or all AI towers have been destroyed.
    # It changes the screen to game over and updates the stored statistics.
    global game_state, game_winner

    game_winner = result
    game_state = "game_over"

    game_statistics["games_played"] += 1
    game_statistics["best_score"] = max(game_statistics["best_score"], player_score)

    if result == "Player Wins":
        game_statistics["wins"] += 1
    else:
        game_statistics["losses"] += 1

    save_stats()


def deploy_player_unit(unit_type, mouse_y):
    # Deploys a player unit after checking the player has enough elixir.
    # The y position comes from the mouse click, but is kept inside the battlefield.
    global player_elixir

    cost = unit_information[unit_type]["cost"]

    # Stop deployment if the player cannot afford the selected unit.
    if player_elixir < cost:
        return

    # Keep the unit away from the top edge and away from the bottom control panel.
    y = max(80, min(mouse_y, battlefield_height - 60))
    x = 180

    player_units.append(Unit(x, y, unit_type, False))
    player_elixir -= cost

    game_statistics["total_units_deployed"] += 1
    player_unit_history.append(unit_type)

    # Keeps only the last five choices so the AI adapts to recent behaviour only.
    if len(player_unit_history) > 5:
        player_unit_history.pop(0)

    save_stats()


def most_used_player_unit():
    # Looks through the player's recent unit history and return the unit used most often.

    if len(player_unit_history) == 0:
        return None

    best_unit = player_unit_history[0]
    best_count = 0

    for name in available_units:
        count = player_unit_history.count(name)

        if count > best_count:
            best_count = count
            best_unit = name

    return best_unit


def choose_ai_unit():
    # Choose which unit the AI should deploy.
    # If the player has a favourite recent unit, the AI selects that unit's counter.
    # Otherwise, the AI chooses based on difficulty and AI style.
    favourite = most_used_player_unit()

    if favourite is not None:
        return unit_information[favourite]["counter"]

    # Set AI spawn delay based on difficulty.
    # Larger delay means the AI waits longer before deploying another unit.
    if selected_difficulty == "Easy":
        return random.choice(["soldier", "archer"])

    if selected_difficulty == "Hard":
        if ai_style == "Aggressive":
            return random.choice(["guardian", "guardian", "soldier"])

        if ai_style == "Defensive":
            return random.choice(["archer", "guardian"])

    return random.choice(available_units)


def deploy_ai_unit():
    # Controls automatic AI deployment.
    # The delay changes depending on difficulty, making Hard spawn units more often.
    global ai_elixir, ai_spawn_timer

    ai_spawn_timer += 1

    if selected_difficulty == "Easy":
        delay = 180
    elif selected_difficulty == "Medium":
        delay = 130
    else:
        delay = 90

    # Wait until the timer reaches the required delay.
    if ai_spawn_timer < delay:
        return

    ai_spawn_timer = 0
    unit_type = choose_ai_unit()
    cost = unit_information[unit_type]["cost"]

    # The AI can only deploy the selected unit if it has enough elixir.
    if ai_elixir >= cost:
        y = random.choice([180, 480])
        ai_units.append(Unit(screen_width - 180, y, unit_type, True))
        ai_elixir -= cost


def draw_arena():
    # Draw the battlefield background, centre wall and two bridge openings.
    screen.blit(arena_background, (0, 0))

    wall_x = screen_width // 2 - 8
    wall_width = 16

    # The middle wall is split into sections so there are two clear bridge gaps.
    wall_parts = [
        pygame.Rect(wall_x, 0, wall_width, 160),
        pygame.Rect(wall_x, 260, wall_width, 90),
        pygame.Rect(wall_x, 450, wall_width, battlefield_height - 450)
    ]

    for wall in wall_parts:
        pygame.draw.rect(screen, (90, 90, 90), wall)
        pygame.draw.rect(screen, BLACK, wall, 2)

    bridge_colour = (150, 105, 60)

    pygame.draw.rect(screen, bridge_colour, (screen_width // 2 - 35, 160, 70, 100))
    pygame.draw.rect(screen, bridge_colour, (screen_width // 2 - 35, 350, 70, 100))

    pygame.draw.rect(screen, BLACK, (screen_width // 2 - 35, 160, 70, 100), 2)
    pygame.draw.rect(screen, BLACK, (screen_width // 2 - 35, 350, 70, 100), 2)


def draw_ui():
    # Draws the bottom control panel, elixir bar, difficulty text, score and unit cards.
    pygame.draw.rect(screen, DARK_GREY, (0, screen_height - control_panel_height, screen_width, control_panel_height))

    # The purple rectangle is the full elixir bar background.
    # The yellow rectangle shows the current amount of available elixir.
    pygame.draw.rect(screen, PURPLE, (20, 20, 200, 30))
    pygame.draw.rect(screen, YELLOW, (20, 20, int(player_elixir * 20), 30))
    draw_text("Elixir: " + str(int(player_elixir)), 30, 25, main_font, BLACK)

    draw_text("Difficulty: " + selected_difficulty, 720, 25)
    draw_text("AI Style: " + ai_style, 720, 55)
    draw_text("Score: " + str(player_score), 720, 85)

    # Draw each unit card and show its elixir cost.
    for i, name in enumerate(available_units):
        x, y = card_locations[i]

        screen.blit(unit_information[name]["card"], (x, y))
        pygame.draw.rect(screen, BLACK, (x + 18, y + 90, 58, 24))
        draw_text(str(i + 1) + ": " + str(unit_information[name]["cost"]), x + 22, y + 92, small_text_font)

        if selected_unit == name:
            pygame.draw.rect(screen, YELLOW, (x - 4, y - 4, 98, 98), 4)

    draw_text("Click a card or press 1/2/3, then click your side to deploy.", 110, screen_height - 28, small_text_font)


def draw_menu():
    # Draw the main menu and return the button rectangles for click detection.
    screen.blit(main_menu_background, (0, 0))

    draw_text("Battle Clash", 350, 90, title_font)
    draw_text("Adaptive AI Real-Time Strategy Game", 300, 145, main_font)

    play_btn = draw_button("Play", 390, 240, 220, 50)
    difficulty_btn = draw_button("Difficulty", 390, 305, 220, 50)
    stats_btn = draw_button("Statistics", 390, 370, 220, 50)
    about_btn = draw_button("About", 390, 435, 220, 50)
    exit_btn = draw_button("Exit", 390, 500, 220, 50)

    return play_btn, difficulty_btn, stats_btn, about_btn, exit_btn


def draw_difficulty_screen():
    # Draw the difficulty selection screen.
    # The chosen difficulty changes the AI spawn speed.
    screen.fill(BLACK)

    draw_text("Select Difficulty", 340, 110, title_font)

    easy = draw_button("Easy", 390, 230, 220, 55)
    medium = draw_button("Medium", 390, 305, 220, 55)
    hard = draw_button("Hard", 390, 380, 220, 55)
    back = draw_button("Back", 390, 460, 220, 55)

    draw_text("Current: " + selected_difficulty, 420, 530, main_font)

    return easy, medium, hard, back


def draw_stats_screen():
    # Draw saved player statistics from the JSON statistics dictionary.
    screen.fill(BLACK)

    draw_text("Statistics", 390, 80, title_font)
    draw_text("Games played: " + str(game_statistics["games_played"]), 360, 180)
    draw_text("Wins: " + str(game_statistics["wins"]), 360, 225)
    draw_text("Losses: " + str(game_statistics["losses"]), 360, 270)
    draw_text("Total units deployed: " + str(game_statistics["total_units_deployed"]), 360, 315)
    draw_text("Best score: " + str(game_statistics["best_score"]), 360, 360)

    back = draw_button("Back", 390, 500, 220, 55)

    return back


def draw_about_screen():
    # Draw a short explanation the main gameplay idea.
    screen.fill(BLACK)

    draw_text("About Battle Clash", 320, 80, title_font)
    draw_text("This is an adaptive AI real-time strategy game.", 220, 180)
    draw_text("The player deploys units using elixir, while the AI responds with counter units.", 160, 225)

    back = draw_button("Back", 390, 500, 220, 55)

    return back


def draw_game_over_screen():
    # Draw the final result screen after the player or AI wins.
    screen.fill(BLACK)

    draw_text(game_winner, 350, 160, title_font, GREEN if game_winner == "Player Wins" else RED)
    draw_text("Final Score: " + str(player_score), 400, 250)

    restart = draw_button("Play Again", 390, 350, 220, 55)
    menu = draw_button("Main Menu", 390, 500, 220, 55)

    return restart, menu


def update_game():
    # update_game runs every frame while the match is being played.
    # It updates resources, AI deployment, tower attacks, unit movement, effects and win conditions.
    global player_elixir, ai_elixir, player_score

    # Regenerate elixir over time, but cap it at 10.
    player_elixir = min(10, player_elixir + 0.03)
    ai_elixir = min(10, ai_elixir + 0.03)

    deploy_ai_unit()

    # Towers automatically attack enemy units if they are within range.
    for tower in player_towers:
        tower.attack(ai_units)

    for tower in ai_towers:
        tower.attack(player_units)

    # Update every unit so they can move towards targets or attack.
    for unit in player_units:
        unit.update(ai_units, ai_towers)

    for unit in ai_units:
        unit.update(player_units, player_towers)

    # Remove defeated AI units and increase the player's score when one is destroyed.
    alive_ai_units = []

    for unit in ai_units:
        if unit.hp > 0:
            alive_ai_units.append(unit)
        else:
            player_score += 10

    ai_units[:] = alive_ai_units

    # Remove dead player units and destroyed towers from the active lists.
    player_units[:] = [unit for unit in player_units if unit.hp > 0]
    player_towers[:] = [tower for tower in player_towers if tower.hp > 0]
    ai_towers[:] = [tower for tower in ai_towers if tower.hp > 0]

    # Update temporary visual effects and remove them when their lifetime ends.
    for text in damage_numbers[:]:
        text.update()

        if text.life <= 0:
            damage_numbers.remove(text)

    for particle in hit_effects[:]:
        particle.update()

        if particle.life <= 0:
            hit_effects.remove(particle)

    # Check win and loss conditions after all movement and combat has been processed.
    if len(ai_towers) == 0:
        finish_game("Player Wins")
    elif len(player_towers) == 0:
        finish_game("AI Wins")


def draw_game():
    # Draw everything that belongs to the active gameplay screen.
    draw_arena()

    for tower in player_towers + ai_towers:
        tower.draw()

    for unit in player_units + ai_units:
        unit.draw()

    for text in damage_numbers:
        text.draw()

    for particle in hit_effects:
        particle.draw()

    draw_ui()


def handle_playing_event(event):
    # Handle keyboard and mouse input during gameplay.
    # Number keys select units, mouse clicks select cards or deploy units.
    global selected_unit, game_state

    # Keyboard shortcuts allow the player to select units quickly.
    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE:
            game_state = "menu"
        elif event.key == pygame.K_1:
            selected_unit = "soldier"
        elif event.key == pygame.K_2:
            selected_unit = "archer"
        elif event.key == pygame.K_3:
            selected_unit = "guardian"

    # Mouse clicks are used to select unit cards and place units on the player's side.
    if event.type == pygame.MOUSEBUTTONDOWN:
        mouse_x, mouse_y = pygame.mouse.get_pos()

        for i, name in enumerate(available_units):
            card_rect = pygame.Rect(card_locations[i][0], card_locations[i][1], 90, 90)

            if card_rect.collidepoint(mouse_x, mouse_y):
                selected_unit = name

        # Units can only be deployed on the player's half of the battlefield.
        if selected_unit is not None and mouse_y < battlefield_height and mouse_x < screen_width // 2:
            deploy_player_unit(selected_unit, mouse_y)


# The game starts by resetting all match values.
running = True
reset_game()

# Empty button rectangles are created first so they exist before the first mouse event.
# They are replaced each frame by the real button rectangles returned from draw functions.
play_btn = pygame.Rect(0, 0, 0, 0)
difficulty_btn = pygame.Rect(0, 0, 0, 0)
stats_btn = pygame.Rect(0, 0, 0, 0)
about_btn = pygame.Rect(0, 0, 0, 0)
exit_btn = pygame.Rect(0, 0, 0, 0)

easy_btn = pygame.Rect(0, 0, 0, 0)
medium_btn = pygame.Rect(0, 0, 0, 0)
hard_btn = pygame.Rect(0, 0, 0, 0)
difficulty_back_btn = pygame.Rect(0, 0, 0, 0)

stats_back_btn = pygame.Rect(0, 0, 0, 0)
about_back_btn = pygame.Rect(0, 0, 0, 0)

restart_btn = pygame.Rect(0, 0, 0, 0)
game_over_menu_btn = pygame.Rect(0, 0, 0, 0)

while running:
    # Limit the game to the chosen frame rate so movement speed remains consistent.
    clock.tick(frame_rate)

    # Draw the correct screen depending on the current game state.
    if game_state == "menu":
        play_btn, difficulty_btn, stats_btn, about_btn, exit_btn = draw_menu()

    elif game_state == "difficulty":
        easy_btn, medium_btn, hard_btn, difficulty_back_btn = draw_difficulty_screen()

    elif game_state == "stats":
        stats_back_btn = draw_stats_screen()

    elif game_state == "about":
        about_back_btn = draw_about_screen()

    elif game_state == "playing":
        update_game()
        draw_game()

    elif game_state == "game_over":
        restart_btn, game_over_menu_btn = draw_game_over_screen()

    # Process player input and window events after drawing the current screen.
    for event in pygame.event.get():
        # Closing the window stops the main loop.
        if event.type == pygame.QUIT:
            running = False

        # Menu button clicks change the screen or exit the game.
        elif game_state == "menu" and event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()

            if play_btn.collidepoint(mx, my):
                reset_game()
                game_state = "playing"
            elif difficulty_btn.collidepoint(mx, my):
                game_state = "difficulty"
            elif stats_btn.collidepoint(mx, my):
                game_state = "stats"
            elif about_btn.collidepoint(mx, my):
                game_state = "about"
            elif exit_btn.collidepoint(mx, my):
                running = False

        # Difficulty screen updates the selected AI difficulty or returns to menu.
        elif game_state == "difficulty" and event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()

            if easy_btn.collidepoint(mx, my):
                selected_difficulty = "Easy"
            elif medium_btn.collidepoint(mx, my):
                selected_difficulty = "Medium"
            elif hard_btn.collidepoint(mx, my):
                selected_difficulty = "Hard"
            elif difficulty_back_btn.collidepoint(mx, my):
                game_state = "menu"

        elif game_state == "stats" and event.type == pygame.MOUSEBUTTONDOWN:
            if stats_back_btn.collidepoint(pygame.mouse.get_pos()):
                game_state = "menu"

        elif game_state == "about" and event.type == pygame.MOUSEBUTTONDOWN:
            if about_back_btn.collidepoint(pygame.mouse.get_pos()):
                game_state = "menu"

        # Game over screen allows the player to restart or return to the menu.
        elif game_state == "game_over" and event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()

            if restart_btn.collidepoint(mx, my):
                reset_game()
                game_state = "playing"
            elif game_over_menu_btn.collidepoint(mx, my):
                game_state = "menu"

        elif game_state == "playing":
            handle_playing_event(event)

    # Refresh the display after drawing and handling input.
    pygame.display.update()

pygame.quit()


# Refrences
# www.pygame.org. (n.d.). pygame.display — pygame v2.1.1 documentation. [online] Available at: https://www.pygame.org/docs/ref/display.html.
# Used for game window and refreshing the display each frame

# www.pygame.org. (n.d.). pygame.event — pygame v2.1.1 documentation. [online] Available at: https://www.pygame.org/docs/ref/event.html.
# Used for player input,system events and closing the application

# www.pygame.org. (n.d.). pygame.time — pygame v2.1.4 documentation. [online] Available at: https://www.pygame.org/docs/ref/time.html.
# Used for controlling the frame rate

# www.pygame.org. (n.d.). pygame.image — pygame v2.0.1.dev1 documentation. [online] Available at: https://www.pygame.org/docs/ref/image.html.
# Used for loading image games

# www.pygame.org. (n.d.). pygame.transform — pygame v2.0.0.dev25 documentation. [online] Available at: https://www.pygame.org/docs/ref/transform.html.
# Used for resizing images

# www.pygame.org. (n.d.). pygame.font — pygame v2.0.0.dev7 documentation. [online] Available at: https://www.pygame.org/docs/ref/font.html.
# Used for Fonts

# www.pygame.org. (n.d.). pygame.draw — pygame v2.1.1 documentation. [online] Available at: https://www.pygame.org/docs/ref/draw.html.
# Used for interface elements and visual effects

# Python (2025). random — Generate pseudo-random numbers — Python 3.8.2 documentation. [online] docs.python.org. Available at: https://docs.python.org/3/library/random.html.
# Used for selecting AI units and generating random values

# Python Software Foundation (2023). json — JSON encoder and decoder — Python 3.8.3rc1 documentation. [online] docs.python.org. Available at: https://docs.python.org/3/library/json.html.
# Used for loading saved statistics

# Python documentation. (2026). math — Mathematical functions. [online] Available at: https://docs.python.org/3/library/math.html#math.hypot .
# Used for calculating the distance between two objects

# docs.python.org. (n.d.). os.path — Common pathname manipulations — Python 3.9.1 documentation. [online] Available at: https://docs.python.org/3/library/os.path.html.
# Used to check if the statistics file already exists

# www.pygame.org. (n.d.). pygame.Rect — pygame v2.0.0.dev25 documentation. [online] Available at: https://www.pygame.org/docs/ref/rect.html.
# Used for buttons, collision detection and positioning

# www.pygame.org. (n.d.). pygame.Surface — pygame v2.0.1.dev1 documentation. [online] Available at: https://www.pygame.org/docs/ref/surface.html.
# Used to create a basic image when the image needed cant load up

# Pygame.org. (2023). pygame.Surface — pygame v2.6.0 documentation. [online] Available at: https://www.pygame.org/docs/ref/surface.html#pygame.Surf.
# Used to load images while keeping their transparent background

