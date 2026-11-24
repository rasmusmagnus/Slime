import pygame
import render_constants
from move_map import MoveMap, PlayerMove
from renderables import Floor, Player, Sky, GoalLine, Renderable, Goal, Ball

GAME_DURATION_MS = 2 * 60 * 1000


def main():
    pygame.init()
    screen = pygame.display.set_mode((render_constants.screen_length, render_constants.screen_height))
    pygame.display.set_caption("Slime Game")

    running = True
    move_map = MoveMap()
    game_objects = []
    sky = Sky()
    floor = Floor()
    left_goal = Goal(True)
    right_goal = Goal(False)
    goal_line_left = GoalLine(True)
    goal_line_right = GoalLine(False)
    player1 = Player(True)
    player2 = Player(False)
    ball = Ball()

    game_objects.append(sky)
    game_objects.append(floor)
    game_objects.append(goal_line_right)
    game_objects.append(goal_line_left)
    game_objects.append(left_goal)
    game_objects.append(right_goal)
    game_objects.append(player1)
    game_objects.append(player2)
    game_objects.append(ball)
    scores = [0, 0]
    score_font = pygame.font.Font(None, 36)
    timer_font = pygame.font.Font(None, 42)
    clock = pygame.time.Clock()
    start_ticks = pygame.time.get_ticks()
    pygame.key.set_repeat(True)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        if not running:
            break

        remaining_ms = max(0, GAME_DURATION_MS - (pygame.time.get_ticks() - start_ticks))
        if remaining_ms > 0:
            pressed = pygame.key.get_pressed()
            moves = [move_map.map[key] for key in move_map.map if pressed[key]]
            if moves:
                reduced = reduce(moves)
                player2.set_player_velocity(reduced[1])
                player1.set_player_velocity(reduced[0])
            else:
                player1.reset_player_velocity()
                player2.reset_player_velocity()

            ball.set_ball_velocity(player1, player2)
            ball.bounce_off_goal_bars((left_goal, right_goal))
            player1.update_player_pos()
            player2.update_player_pos()
            ball.update_ball_pos()

            if left_goal.contains_ball(ball):
                scores[1] += 1
                ball.reset()
            elif right_goal.contains_ball(ball):
                scores[0] += 1
                ball.reset()

        render_screen(screen, game_objects)
        render_hud(screen, score_font, timer_font, scores, remaining_ms)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

def reduce(moves : list[PlayerMove]):
    player_1_moves = [move for move in moves if move.is_player_one == True] 
    player_2_moves = [move for move in moves if move.is_player_one == False]
    player_1_move = PlayerMove((0,0), True)
    for i in range(len(player_1_moves)):
        player_1_move = player_1_move.add(player_1_moves[i])
    player_2_move = PlayerMove((0,0), False)
    for i in range(len(player_2_moves)):
        player_2_move = player_2_move.add(player_2_moves[i])
    return (player_1_move, player_2_move)


def render_screen(screen, game_objects: list[Renderable]):
    for obj in game_objects:
        obj.render(screen)


def render_hud(screen, score_font, timer_font, scores, remaining_ms):
    player_one = score_font.render(f"P1  {scores[0]}", True, (0, 255, 0))
    player_two = score_font.render(f"P2  {scores[1]}", True, (255, 0, 0))
    seconds = (remaining_ms + 999) // 1000
    timer = timer_font.render(f"{seconds // 60}:{seconds % 60:02}", True, (255, 255, 255))

    screen.blit(player_one, (16, 12))
    screen.blit(player_two, (render_constants.screen_length - player_two.get_width() - 16, 12))
    screen.blit(timer, (render_constants.screen_length // 2 - timer.get_width() // 2, 10))

    if remaining_ms == 0:
        if scores[0] > scores[1]:
            result = "P1 WINS"
        elif scores[1] > scores[0]:
            result = "P2 WINS"
        else:
            result = "DRAW"

        overlay = pygame.Surface((render_constants.screen_length, render_constants.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        result_text = timer_font.render(result, True, (255, 255, 255))
        result_rect = result_text.get_rect(center=(render_constants.screen_length // 2, render_constants.screen_height // 2))
        screen.blit(result_text, result_rect)


if __name__ == "__main__":
    main()
