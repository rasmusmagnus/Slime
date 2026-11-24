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
        self.gravity_acc =  0.00006 if self.center[1]  < render_constants.floor_height else 0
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
    radius = render_constants.slime_height/3
    gravity =  0.0006


    def __init__(self):
        self.center = np.array([300, 50], dtype=float)
        self.velocity = np.array([0, 0], dtype=float)

    def set_ball_velocity(self, player1: Player, player2: Player):
        #Collision with walls
        if self.center[0] <= self.radius and self.velocity[0] < 0:
            self.velocity = self.velocity *np.array([-0.75,1])
        if self.center[0] + self.radius >= render_constants.screen_length and self.velocity[0] > 0:
            self.velocity = self.velocity *np.array([-0.75,1])

        #Collision with ground
        is_above_ground = self.center[1] + self.radius  < render_constants.floor_height
        self.gravity =  0.00006 if is_above_ground else 0
        if is_above_ground:
            self.velocity += np.array([0, self.gravity])
        else:
            self.velocity *= np.array([0.9, -0.5])

        #Collision with players
        players = [player1, player2]
        for player in players:
            if self.distance(self.center, player.center) <= self.radius + player.height and self.center[1] <= player.center[1]:
                collision_vector = self.center - player.center
                collision_vector /= np.linalg.norm(collision_vector)
                self.velocity -= 2 * np.dot(self.velocity, collision_vector) * collision_vector
                self.velocity /= np.linalg.norm(self.velocity)
                self.velocity = self.velocity*0.2
                bonus_speed = 1
                #self.velocity += player.velocity*1.01
                #self.velocity += np.array([player.velocity[0]+bonus_speed if player.velocity[0] >= 0 else player.velocity[0]-bonus_speed, player.velocity[1]*1.01])*0.25
                self.center = collision_vector * ( self.radius + player.height+1) + player.center
            
                #self.velocity = (player.velocity[0] + 0.01 if player.velocity[0] >= 0 else player.velocity[0]-0.01, player.velocity[1]*1.01)


        #Collision with goal posts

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

    def render(self, screen):
        lines_seperation_distance = render_constants.goal_width / 7 

        x_shift = 0

        if self.is_left_goal:
            x_shift = 0
        else:
            x_shift = render_constants.screen_length - render_constants.goal_width

        for i in range(0, 8):
            
            line_width = 1

            if i == 7 and self.is_left_goal:
                line_width = 4
            elif i == 0 and not self.is_left_goal:
                line_width = 4
            point_lower = (x_shift + lines_seperation_distance * i, render_constants.floor_height)
            point_upper = (x_shift + lines_seperation_distance * i, render_constants.floor_height - render_constants.goal_height)
            pygame.draw.line(screen, (255, 255, 255), point_lower, point_upper, line_width)

        for i in range (0, 15):
            point_left = (x_shift, render_constants.floor_height - lines_seperation_distance * i)
            point_right = (x_shift + render_constants.goal_width , render_constants.floor_height - lines_seperation_distance * i)
            pygame.draw.line(screen, (255, 255, 255), point_left, point_right)
