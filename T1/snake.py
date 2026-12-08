"""T1 – Snake procédural : le code de départ (étape 1).

D'après le TP « Snake » de Thierry Parmentelat et Aurélien Noce
(github.com/flotpython/exos-python), réécrit pour le cours AP Python.

Lancez-le avec :  uv run snake.py
Testez-le avec :  uv run pytest
"""

from random import randint

import pygame as pg

# Le plateau : X × Y cases de W × H pixels (étape 3).
X, Y = 30, 30
W, H = 20, 20

UP, DOWN, LEFT, RIGHT = (0, -1), (0, +1), (-1, 0), (+1, 0)


# --- logique du jeu : aucune fonction ici ne dessine -------------------------
# Ces fonctions sont vérifiées par les tests (tests/test_snake.py) :
# gardez leur nom et leurs paramètres.


def in_scope(tile):
    """Vrai si la case `tile` = (x, y) est sur le plateau."""
    return 0<=x<30 and 0<=y<30


def next_head(snake, direction):
    """La case où arrive la tête (le dernier élément de `snake`)."""
    return (snake[-1][0] + direction[0], snake[-1][1] + direction[1])

def turn(direction, key):
    """La nouvelle direction après l'appui sur la touche `key` (ex. pg.K_UP)."""
    touche=direction
    if key==pg.K_UP:
        touche=UP
    elif key==pg.K_DOWN:
        touche=DOWN
    elif key==pg.K_LEFT:
        touche=LEFT
    elif key==pg.K_RIGHT:
        touche=RIGHT
    interdit = (direction[0]*-1,direction[1]*-1)
    if touche!=interdit:
        return touche
    else:
        return direction

def move(snake, direction, fruit):
    """Avance le serpent d'une case, en modifiant la liste `snake` sur place.

    Renvoie ce qui s'est passé : "ate", "moved", "self-bite" ou "out-of-board".
    """
    snake.append(next_head(snake,direction))
    if not fruit:
        snake.pop(0)
    return "moved"


def random_fruit(snake):
    x,y = randint(0,29),randint(0,29)
    return (x,y)



def draw_rect(screen,x,y,color):
    rect = pg.Rect(x*20,20*y,20,20)
    pg.draw.rect(screen, color, rect)

def draw_snake(screen,snake):
    for i,j in snake:
        draw_rect(screen,i,j, (0,150,0))
# --- la boucle de jeu --------------------------------------------------------


def main():
    pg.init()
    screen = pg.display.set_mode((600, 600))
    clock = pg.time.Clock()
    running = True
    snake = [(10, 15), (11, 15), (12, 15)]
    direction=(0,1)
    while running:
        # au plus 1 image par seconde
        clock.tick(6)

        # 1. les événements : il faut les lire, sinon la fenêtre ne répond pas
        for event in pg.event.get():
            if (event.type == pg.QUIT) or (event.type==pg.KEYDOWN and event.key==pg.K_q):
                running=False
            if event.type==pg.KEYDOWN and event.key in [pg.K_UP,pg.K_DOWN,pg.K_RIGHT,pg.K_LEFT]:
                direction=turn(direction, event.key)

        screen.fill((255,255,255))

        for i in range(0,31):
            for j in range(0,31):
                if (i+j)%2==1:
                    draw_rect(screen, i,j,(240,240,240))
        
        
        draw_snake(screen, snake)
        x,y = random_fruit(snake)
        draw_rect(screen, x,y,(200,0,0))
        


        # 2. l'état (rien pour l'instant)
        move(snake,direction,False)
        # 3. l'affichage : on prépare l'image en mémoire...
        # ... puis on l'envoie à l'écran, une seule fois par tour de boucle
        pg.display.update()
    pg.quit()

# Ce bloc ne s'exécute que si l'on lance ce fichier (uv run snake.py),
# pas quand un autre fichier fait `import snake` (les tests, par ex.).
if __name__ == "__main__":
    main()
