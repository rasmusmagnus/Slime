import pygame
import render_constants
import numpy as np
from abc import ABC, abstractmethod
from move_map import PlayerMove



class Renderable(ABC):

    @abstractmethod
    def render(screen):
        pass


class Player(Renderable):
    height = 0
    color = (128, 128, 128)
    center: np.ndarray
    velocity: np.ndarray
    gravity_acc = 0

    def __init__(self, is_player_one):
        self.height = render_constants.slime_height
        self.is_player_one = is_player_one
        self.velocity = np.array([0, 0], dtype=float)
        if self.is_player_one:
            self.color = (0,255, 0)
            self.center = np.array([300, 300], dtype=float)
        else:
            self.color = (255, 0, 0)
            self.center = np.array([400, 200], dtype=float)

    #def move(self, player_move : PlayerMove):
        #self.center = [self.center[i] + player_move.move[i] for i in range(len(player_move.move))]

    def set_player_velocity(self, player_move : PlayerMove):
        self.velocity[0] = player_move.move[0]
        if self.center[1] >= render_constants.floor_height:
            self.velocity[1] = player_move.move[1]

    def reset_player_velocity(self):
        self.velocity[0] = 0
        
    def update_player_pos(self):
        self.gravity_acc = 0.35 if self.center[1] < render_constants.floor_height else 0
        self.velocity += np.array([0, self.gravity_acc])
        self.center += self.velocity
        self.center[1] = min(self.center[1], render_constants.floor_height)
        


    def render(self, screen):
        radius = self.height
        pygame.draw.circle(screen, self.color, self.center, radius, draw_top_left=True, draw_top_right=True)


class Ball(Renderable):
    height = 0
    color = (255, 255, 255)
    center: np.ndarray
    velocity: np.ndarray
    radius = render_constants.slime_height/2.5
    gravity = 0.5
    player_restitution = 0.8
    player_tangent_transfer = 0.1
    max_velocity = 15
    min_bounce_velocity = 3
    max_vertical_velocity = 20


    def __init__(self):
        self.center = np.array([300, 50], dtype=float)
        self.velocity = np.array([0, 0], dtype=float)

    def reset(self):
        self.center[:] = (render_constants.screen_length / 2, 50)
        self.velocity[:] = 0

    def set_ball_velocity(self, player1: Player, player2: Player):
        #Collision with walls
        if self.center[0] <= self.radius and self.velocity[0] < 0:
            self.velocity = self.velocity *np.array([-0.75,1])
        if self.center[0] + self.radius >= render_constants.screen_length and self.velocity[0] > 0:
            self.velocity = self.velocity *np.array([-0.75,1])

        #Ground collision and gravity
        on_ground = self.center[1] + self.radius >= render_constants.floor_height
        if on_ground:
            self.center[1] = render_constants.floor_height - self.radius
            if self.velocity[1] > 0:
                if(self.velocity[1]> self.min_bounce_velocity):
                    self.velocity[1] *= -0.65
            elif self.velocity[1] < 0:
                self.velocity[1] += self.gravity
            if abs(self.velocity[1]) < 0.4:
                self.velocity[1] = 0
            self.velocity[0] *= 0.9
        else:
            self.velocity[1] += self.gravity
            if(self.velocity[1]> self.max_vertical_velocity):
                self.velocity[1] = self.max_vertical_velocity


        #Collision with players
        players = [player1, player2]
        for player in players:
            self.bounce_off_player(player)

        if(np.linalg.norm(self.velocity)>self.max_velocity):
            self.velocity = self.velocity /np.linalg.norm(self.velocity) * self.max_velocity


        #Collision with goal posts

    def bounce_off_player(self, player: Player):
        offset = self.center - player.center
        distance = np.linalg.norm(offset)
        minimum_distance = self.radius + player.height
        if distance > minimum_distance or self.center[1] > player.center[1]:
            return

        if distance > 0:
            normal = offset / distance
        else:
            normal = np.array([0, -1], dtype=float)

        # Separate overlapping circles so a single contact cannot bounce repeatedly.
        self.center = player.center + normal * (minimum_distance + 1e-6)

        relative_velocity = self.velocity - player.velocity
        normal_speed = np.dot(relative_velocity, normal)
        if normal_speed < 0:
            self.velocity -= (1 + self.player_restitution) * normal_speed * normal
            self.velocity[0] += player.velocity[0] * self.player_tangent_transfer
        else:
            self.velocity[1]=0

    def bounce_off_goal_bars(self, goals):
        if self.velocity[1] <= 0:
            return

        previous_bottom = self.center[1] + self.radius
        next_bottom = previous_bottom + self.velocity[1]
        for goal in goals:
            overlaps_bar = (
                self.center[0] + self.radius >= goal.left
                and self.center[0] - self.radius <= goal.right
            )
            if previous_bottom <= goal.top <= next_bottom and overlaps_bar:
                self.center[1] = goal.top - self.radius
                self.velocity[1] = -abs(self.velocity[1]) * 0.7
                return

    def update_ball_pos(self):
        self.center += self.velocity
        self.center[0] = np.clip(self.center[0], self.radius, render_constants.screen_length - self.radius)
        self.center[1] = min(self.center[1], render_constants.floor_height - self.radius)

    def render(self, screen):
        pygame.draw.circle(screen, self.color, self.center, self.radius)

    @staticmethod
    def distance(x: np.ndarray, y: np.ndarray):
        return np.linalg.norm(x - y)


class Sky(Renderable):
    colour = (1, 1, 255)
    def __init__(self):
        pass

    def render(self, screen):
        screen.fill(self.colour)


class GoalLine(Renderable):

    width = 3
    length = 0
    is_left_line = True
    def __init__(self, is_left_line):
        self.length = render_constants.screen_length*0.1
        self.is_left_line = is_left_line 


    def render(self, screen):
        screen_width = screen.get_size()[0]
        screen_height = screen.get_size()[1]
        if self.is_left_line:
            pygame.draw.line(screen, (255, 255, 255), (0,screen_height*(1-render_constants.floor_size_pct)), (self.length, screen_height*(1-render_constants.floor_size_pct)), self.width)
        else:
            pygame.draw.line(screen, (255, 255, 255), (screen_width-self.length,screen_height*(1-render_constants.floor_size_pct)), (screen_width, screen_height*(1-render_constants.floor_size_pct)), self.width)

class Floor(Renderable):
    height = 0
    color = (128, 128, 128)

    def __init__(self):
        height = render_constants.floor_size_pct * render_constants.screen_height


    def render(self, screen):
        rect = pygame.Rect(0,render_constants.screen_height*(1-render_constants.floor_size_pct),render_constants.screen_length,render_constants.screen_height*render_constants.floor_size_pct)
        screen.fill(self.color, rect)


class Goal(Renderable):
    is_left_goal = True

    def __init__(self, is_left_goal : bool):
        self.is_left_goal = is_left_goal
        self.left = 0 if self.is_left_goal else render_constants.screen_length - render_constants.goal_width
        self.right = self.left + render_constants.goal_width
        self.top = render_constants.floor_height - render_constants.goal_height
        self.bar = ((self.left, self.top), (self.right, self.top))

    def contains_ball(self, ball: Ball):
        return (
            self.left + ball.radius <= ball.center[0] <= self.right - ball.radius
            and self.top + ball.radius <= ball.center[1] <= render_constants.floor_height - ball.radius
        )

    def render(self, screen):
        lines_seperation_distance = render_constants.goal_width / 7 

        for i in range(0, 8):
            
            line_width = 1

            if i == 7 and self.is_left_goal:
                line_width = 4
            elif i == 0 and not self.is_left_goal:
                line_width = 4
            point_lower = (self.left + lines_seperation_distance * i, render_constants.floor_height)
            point_upper = (self.left + lines_seperation_distance * i, render_constants.floor_height - render_constants.goal_height)
            pygame.draw.line(screen, (255, 255, 255), point_lower, point_upper, line_width)

        for i in range (0, 15):
            point_left = (self.left, render_constants.floor_height - lines_seperation_distance * i)
            point_right = (self.right, render_constants.floor_height - lines_seperation_distance * i)
            pygame.draw.line(screen, (255, 255, 255), point_left, point_right)

        pygame.draw.line(screen, (255, 255, 255), *self.bar, 4)
