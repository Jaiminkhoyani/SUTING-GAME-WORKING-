import arcade
import math
import random

screen_with = 900
screen_height = 600
screen_title = "Space Shooter"

PLAYER_SCALE = 0.3
PLAYER_SPEED = 5
PLAYER_TURN_SPEED = 3
PLAYER_SHOOT_COOLDOWN = 0.2

BULLET_SPEED = 10
BULLET_SCALE = 0.8

ENEMY_SPAWN_RATE = 1.0
ENEMY_SPEED_MIN = 1
ENEMY_SPEED_MAX = 3
ENEMY_SCALE = 0.4

ENEMY_TYPE = ['NORMAL','BOOS']
ENEMY_SHOOT_COOLDOWN = 2.0
ENEMY_BULLET_SPEED = 5
ENEMY_BULLET_COLOR = arcade.color.RED

PARTICLE_COUNT = 5
PARTICLE_SPEED = 3
PARTICLE_FADE_RATE = 8


class powerup:
    def __init__(self, x, y, power_type):
        self.x = x
        self.y = y
        self.type = power_type
        self.radius = 20
        self.speed_y = -1
        
        if self.type == 'repid_fire':
            self.color = arcade.color.CYAN
        elif self.type == 'shield':
            self.color = arcade.color.BLUE
        else:
            self.color = arcade.color.GREEN
    
    def update(self):
        self.y += self.speed_y    
        
    def draw(self):
        arcade.draw_circle_filled(self.x, self.y, self.radius, self.color)
        if self.type == 'rapid_fire':
            arcade.draw_text("<>", self.x - 6, self.y - 
                             6, arcade.color.WHITE,12)
        elif self.type == 'shield':
            arcade.draw_text("S", self.x - 6, self.y -
                             6, arcade.color.WHITE, 12)
        else:
            arcade.draw_text("H", self.x - 6, self.y -
                             6, arcade.color.WHITE, 12)
            
class Enemy:
    def __init__(self):
        side = random.choice(['top', 'bottom', 'left', 'right'])
        if side == 'top':
            self.x = random.uniform(0, screen_with)
            self.y = screen_height + 20
        elif side == 'bottom':
            self.x = random.uniform(0, screen_with)
            self.y = -20
        elif side == 'right':
            self.x = screen_with + 20
            self.y = random.uniform(0, screen_height)
        else:
            self.x = -20
            self.y = random.uniform(0, screen_height)
            
        self.speed = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        self.angle = 0
        self.radius = 150 * ENEMY_SCALE
        self.health = 1
    
    def update(self, player_x, player_y):
        dx = player_x - self.x
        dy = player_y - self.y
        self.angle = math.degrees(math.atan2(dy, dx))
        
        self.x += math.cos(math.radians(self.angle)) * self.speed
        self.y += math.sin(math.radians(self.angle)) * self.speed    
        
    def draw(self):
        arcade.draw_triangle_filled(
            self.x + math.cos(math.radians(self.angle)) * self.radius * 2,
            self.y + math.sin(math.radians(self.angle)) * self.radius * 2,
            self.x + math.cos(math.radians(self.angle + 140)) * self.radius,
            self.y + math.sin(math.radians(self.angle + 140)) * self.radius,
            self.x + math.cos(math.radians(self.angle - 140)) * self.radius,
            self.y + math.sin(math.radians(self.angle - 140)) * self.radius,
            arcade.color.BLUE
        )
    def draw_health_bar(self):
        if self.health < self.max_health:
            bar_with = 50
            bar_height = 6
            health_percentang = self.health / self.max_health
            health_winth = bar_with * health_percentang
            
            bar_x=self.x
            bar_y=self.y + self.radius + 20
            
            arcade.draw_rectangle_filled(
                bar_x, bar_y, bar_with, bar_height, arcade.color.RED)
            arcade.draw_rectangle_filled(
                bar_x - (bar_with - health_winth) / 2, bar_y, health_winth, bar_height, arcade.color.GREEN)
            arcade.draw_rectangle_outline(
                bar_x, bar_y, bar_with, bar_height, arcade.color.WHITE,1)
            
            
    def is_off_screen(self):
        return (self.x < -50 or self.x > screen_with + 50 or
                self.y < -50 or self.y > screen_height + 50)
        
        
class Bullet:
    def __init__(self, x, y, angle):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = BULLET_SPEED
        self.radius = 4 * BULLET_SCALE
        
    def update(self):
        self.x += math.cos(math.radians(self.angle)) * self.speed
        self.y += math.sin(math.radians(self.angle)) * self.speed
        
    def draw(self):
        arcade.draw_circle_filled(
            self.x, self.y, 5 * BULLET_SCALE, arcade.color.YELLOW)
        
    def is_off_screen(self):
        return (self.x < 0 or self.x > screen_with or
                self.y < 0 or self.y > screen_height)


class GameWindow(arcade.Window):
    def __init__(self):
        super().__init__(screen_with, screen_height, screen_title)
        arcade.set_background_color(arcade.color.BLACK)
        
        self.player_x = screen_with // 2
        self.player_y = screen_height // 2
        self.player_angle = 0
        self.player_radius = 150* PLAYER_SCALE
        
        self.enemies = []
        self.bullets = []
        self.shoot_cooldown = 0
        
        self.score = 0
        self.health = 100
        self.game_over = False
        
        self.keys_pressed = set()
    def on_draw(self):
        arcade.start_render()
        
        arcade.draw_triangle_filled(
            self.player_x +
             math.cos(math.radians(self.player_angle)) *
             self.player_radius * 1.5,
            self.player_y +
             math.sin(math.radians(self.player_angle)) *
             self.player_radius * 1.5,
            self.player_x +
             math.cos(math.radians(self.player_angle + 150)) *
             self.player_radius,
            self.player_y +
             math.sin(math.radians(self.player_angle + 150)) *
             self.player_radius,
            self.player_x +
             math.cos(math.radians(self.player_angle - 150)) *
             self.player_radius,
            self.player_y +
             math.sin(math.radians(self.player_angle - 150)) *
             self.player_radius,
            arcade.color.WHITE
        )
        
        for bullet in self.bullets:
            bullet.draw()
            
        for enemy in self.enemies:
            enemy.draw()
            
    def on_update (self, delta_time):
        self.shoot_cooldown -= delta_time  
        
        self.enemy_spawn_timer -= delta_time      
        
        if arcade.key.SPACE in self.keys_pressed:
            self.shoot()
        
        if self.enemy_spawn_timer <= 0:
            self.enemies.append(Enemy())   
            self.enemy_spawn_timer = ENEMY_SPAWN_RATE
            
        if arcade.key.W in self.keys_pressed:
            self.player_y += PLAYER_SPEED
        if arcade.key.S in self.keys_pressed:
            self.player_y -= PLAYER_SPEED
        if arcade.key.A in self.keys_pressed:
            self.player_x -= PLAYER_SPEED
        if arcade.key.D in self.keys_pressed:
            self.player_x += PLAYER_SPEED
            
        self.player_x = max(self.player_radius, min(
            screen_with - self.player_radius, self.player_x))
        self.player_y = max(self.player_radius, min(
            screen_height - self.player_radius, self.player_y))
        
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
                
        for enemy in self.enemies[:]:
                enemy.update(self.player_x, self.player_y)
                
                distance = math.sqrt((enemy.x - self.player_x) ** 2 +(enemy.y - self.player_y) ** 2)
                
                if distance < enemy.radius + self.player_radius:
                    self.health -= 10
                    self.enemies.remove(enemy)
                    if self.health <= 0:
                        self.game_over = True
                elif enemy.is_off_screen():
                    self.enemies.remove(enemy)
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                distance = math.sqrt((bullet.x - enemy.x)
                                    ** 2 + (bullet.y - enemy.y) ** 2)
                if distance < bullet.radius + enemy.radius:
                    self.bullets.remove(enemy)
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    self.score += 10
                    break
                    
        for enemy in self.enemies[:]:
            enemy.update(self.player_x, self.player_y)
            
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
                
    def shoot(self):
        if self.shoot_cooldown <= 0:
            bullet_x = self.player_x + \
                math.cos(math.radians(self.player_angle)) * self.player_radius
            bullet_y = self.player_y + \
                math.sin(math.radians(self.player_angle)) * self.player_radius
            self.bullets.append(Bullet(bullet_x, bullet_y, self.player_angle))
            self.shoot_cooldown = PLAYER_SHOOT_COOLDOWN
            
    def on_key_press(self, key, modifiers):
        self.keys_pressed.add(key)
        
        if key == arcade.key.R and self.game_over:
            self.keys_pressed.add(key)
        
    def on_key_release(self, key, modifiers):
        if key in self.keys_pressed:
            self.keys_pressed.remove(key)
            
    def on_mouse_motion(self, x, y, dx, dy):
        dx = x - self.player_x
        dy = y - self.player_y
        self.player_angle = math.degrees(math.atan2(dy, dx))
    
    def on_mouse_press(self, x, y, button, modifiers):
        if button == arcade.MOUSE_BUTTON_LEFT:
            self.shoot()
            
    def restart_game(self):
        self.player_x = screen_with // 2
        self.player_y = screen_height // 2
        self.player_angle = 0
        self.enemies.clear()
        self.bullets.clear()
        self.shoot_cooldown = 0
        self.enemy_spawn_timer = 0
        self.score = 0
        self.health = 100
        self.game_over = False
        
def main():
    window = GameWindow()
    arcade.run()
    
if __name__ == "__main__":
    main()
    