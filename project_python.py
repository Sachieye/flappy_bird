from pygame import *
from random import randint, choice
from config import *

init()
font.init()

# INSTANCIACIÓN DE OBJETOS
screen = display.set_mode((ANCHO, ALTO))
display.set_caption(TITULO)
clock = time.Clock()

bg_x = 0
GAP = 200
gap_y = 200
# BACKGROUND
background = transform.scale(image.load(BACKGROUND_IMG), (ANCHO, ALTO))
#game over
gameover_bg = transform.scale(image.load(GAMEOVER), (ANCHO, ALTO))
#victoria
victoria_bg = transform.scale(image.load(VICTORIA), (ANCHO, ALTO))
#reposo
repos_bg = transform.scale(image.load(REPOS), (ANCHO, ALTO))
#inicio
start_bg = transform.scale(image.load(START), (ANCHO, ALTO))

# Trabajo con fuentes
font_1 = font.Font(FONT1, 40)
font_2 = font.Font(FONT2, 30)

#VARIABLES DE CONDICION DE VICTORIA Y DERROTA
puntos = 0
result = ""
golpe = 0
cool = 0
cool_coin = 0

# clases
class GameSprite(sprite.Sprite):
    def __init__(self, sprite_img, cord_x, cord_y, sprite_width, sprite_height, speed):
        super().__init__()
        self.width = sprite_width
        self.height = sprite_height
        self.image = transform.scale(image.load(sprite_img), (self.width, self.height))
        self.rect = self.image.get_rect()
        self.mask = mask.from_surface(self.image) #PARA PODER USAR MASK
        self.rect.x = cord_x
        self.rect.y = cord_y # vel_y
        self.vel_y = 0


    def reset(self, surface):
        surface.blit(self.image, (self.rect.x, self.rect.y))

class Player(GameSprite):
    def __init__(self, sprite_img, cord_x, cord_y, sprite_width, sprite_height, speed):
        super().__init__(sprite_img, cord_x, cord_y, sprite_width, sprite_height, speed)

        self.frames = [
            transform.scale(image.load("bird.png"), (self.width, self.height)),
            transform.scale(image.load("birddown.png"), (self.width, self.height)),
            transform.scale(image.load("birdup.png"), (self.width, self.height))
        ]
        #CAMBIA LAS IMG

        self.frame = 0 
    def update(self):
        self.vel_y += 0.2
        self.rect.y += self.vel_y

        self.frame += 0.2
        if self.frame >= len(self.frames):
            self.frame = 0

        self.image = self.frames[int(self.frame)]

    def jump(self):
        self.vel_y = -5 

class Pipe(GameSprite):
    def update(self):
        self.rect.x -= 5
        #APARECE OTRA COLUMNA
        if self.rect.right < 0:
            self.rect.x += 1500
            self.rect.y = randint(-300, 200)

class Coin(GameSprite):
    def update(self):
        self.rect.x -= 5

        if self.rect.right < 0:
            self.rect.x += 1500
            self.rect.y = randint(150, 250)
        
#PINTANDO OBJ
bird = Player(BIRD1, (ANCHO - 570) // 2, ALTO - 450, 50, 40,3)
wall = Player(GROUND, 1, 700, 700, 285,3)
pipes = sprite.Group()
coins = sprite.Group()

for i in range(5):
    pipe = Pipe(PIPES, ANCHO + i * 600, 0, 60, 800, 0)
    pipes.add(pipe)

#MONEDA POR TUBERIAs
for i in range(4):
    coin = Coin(COIN, ANCHO + randint(0, 2000), randint(150, 500), 40, 40, 0 ) #PARA COLOCARLO DENTRO DEL HUECO
    coins.add(coin)

#GAME LOOP
run = True
finish = False # Variable para controlar estados (Ej: Pantalla de Game Over)
inicio = True

time_init = time.get_ticks()

while run:
    # GESTIÓN DE EVENTOS
    for e in event.get():
        if e.type == QUIT:
            run = False
        
        # Reinicio del juego con una tecla
        if e.type == KEYDOWN:
            if e.key == K_p:
                inicio = False

            if e.key == K_r:
                finish = False
                inicio = False
                puntos = 0
                result = ""
                golpe = 0
                cool = 0
                time_init = time.get_ticks()
                bg_x -= 2
                screen.blit(background, (bg_x, 0))
                screen.blit(background, (bg_x + ANCHO, 0))
                bird = Player(BIRD1, (ANCHO - 570) // 2, ALTO - 450, 50, 40,3)

            if e.key == K_SPACE and not inicio:
                bird.jump()

    if inicio:
        screen.blit(start_bg, (0, 0))

    elif not finish:
        
        bg_x -= 2
        screen.blit(background, (bg_x, 0))
        screen.blit(background, (bg_x + ANCHO, 0))

        if bg_x <= -ANCHO:
            bg_x = 0

        pipes.draw(screen)
        pipes.update()
        bird.reset(screen)
        bird.update() 
        coins.draw(screen)
        coins.update()
        wall.reset(screen)

        if bird.rect.colliderect(wall.rect):
            finish = True
            puntos -=1
        if bird.rect.y <= 0:
            finish = True
            puntos -=1

        #CRONOMETRO
        current_time = time.get_ticks()
        segundos = (current_time - time_init) //1000
        minutos = segundos // 60
        segundos = segundos % 60

        puntos_t = font_1.render(f'PUNTOS: {puntos}', 1, PINK)
        screen.blit(puntos_t, (20, 20))
        golpe_t = font_1.render(f'TOUCHED: {golpe}', 1, PINK)
        screen.blit(golpe_t, (20, 60))
        timer_t = font_1.render(f'TIME: {minutos:02}:{segundos:02}', 1, PINK)
        screen.blit(timer_t, (20, 100))
        
        if cool > 0:
            cool -= 1
        if cool_coin > 0:
            cool_coin -= 1
        #COLISIONES
        #MASK SE ENCARGA DE TRABAJAR CON PIXELES DE COLOR, NO TOMA EN CUENTA LOS TRANSPARENTE
        #TUBERIAS Y PLAYER
        if sprite.spritecollide(bird, pipes, False, sprite.collide_mask) and cool == 0 :
            golpe += 1
            cool = 60

        #COIN Y PLAYER
        touched = sprite.spritecollide(bird, coins, False) 
        if touched and cool_coin == 0:
            puntos += len(touched)
            cool_coin = 40

            for moneda in touched:
                
                pipe_random = choice(pipes.sprites( ))
                print(pipe_random.rect.x, pipe_random.rect.y)
                moneda.rect.x = pipe_random.rect.x + 10
                moneda.rect.y = pipe_random.rect.y + 400        

            #WIN
        if puntos >= 10:
            finish = True
            result = "victoria"
        
            #LOST
        if golpe >= 7:
            finish = True
            result = "derrota"

    else:
        if result == "victoria":
            screen.blit(victoria_bg, (0, 0))
            puntos_t = font_2.render(f'PUNTOS: {puntos}', 1, WHITE)
            screen.blit(puntos_t, (80, 510))
            golpe_t = font_2.render(f'TOUCHED: {golpe}', 1, WHITE)
            screen.blit(golpe_t, (80, 545))
            timer_t = font_2.render(f'TIME: {minutos:02}:{segundos:02}', 1, WHITE)
            screen.blit(timer_t, (80, 580))

        elif result == "derrota":
            screen.blit(gameover_bg, (0, 0))
            puntos_t = font_2.render(f'PUNTOS: {puntos}', 1, GREEN)
            screen.blit(puntos_t, (120, 240))
            golpe_t = font_2.render(f'TOUCHED: {golpe}', 1, GREEN)
            screen.blit(golpe_t, (120, 300))
            timer_t = font_2.render(f'TIME: {minutos:02}:{segundos:02}', 1, GREEN)
            screen.blit(timer_t, (120, 360))
        else:
            screen.blit(repos_bg, (0, 0))

    #ACTUALIZACION EN SCREEN
    display.update()
    clock.tick(FPS)

#CERRAR 
quit()