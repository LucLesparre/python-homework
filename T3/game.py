"""T3 – le cœur du jeu : les règles du Snake à deux, sans rien dessiner.

Ce fichier n'importe pas pygame : les tests, votre bot et l'arène du tournoi
l'importent sans ouvrir de fenêtre. L'affichage vit dans render.py.
"""

import random
from dataclasses import dataclass

# Le plateau : X × Y cases.
X, Y = 20, 20
MAX_TURNS = 500  # au-delà, la partie s'arrête : le plus long gagne

Tile = tuple[int, int]
Direction = tuple[int, int]

UP, DOWN, LEFT, RIGHT = (0, -1), (0, +1), (-1, 0), (+1, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)


@dataclass(frozen=True)
class Snake:
    body: tuple[Tile, ...]  # la tête en dernier, comme en T1
    direction: Direction
    alive: bool = True

    def head(self) -> Tile:
        return self.body[-1]
    def __len__(self):
        return len(self.body)
    def __getitem__(self,indice):
        return self.body[indice]
    


@dataclass(frozen=True)
class State:
    snakes: tuple[Snake, ...]  # un serpent (solo) ou deux (duel)
    fruit: Tile
    seed: int = 0  # la graine de la partie : elle fixe où tombent les fruits
    turn: int = 0  # le nombre de tours déjà joués


# --- les briques, déjà écrites ------------------------------------------------


def in_scope(tile: Tile) -> bool:
    """Vrai si la case est sur le plateau."""
    x, y = tile
    return 0 <= x < X and 0 <= y < Y


def next_head(snake: Snake, direction: Direction) -> Tile:
    """La case où arrive la tête si le serpent va dans `direction`."""
    x, y = snake.head()
    dx, dy = direction
    return (x + dx, y + dy)


def is_reverse(a: Direction, b: Direction) -> bool:
    """Vrai si `a` et `b` sont opposées (un demi-tour)."""
    return (a[0] + b[0], a[1] + b[1]) == (0, 0)


def place_fruit(seed: int, turn: int, occupied) -> Tile:
    """Une case libre, tirée au hasard ; toujours la même pour la même graine et le même tour.

    Le hasard est fixé par (seed, turn) : rejouer une partie redonne les mêmes fruits.
    """
    rng = random.Random(seed * 100_003 + turn)
    free = [(x, y) for x in range(X) for y in range(Y) if (x, y) not in occupied]
    return rng.choice(free)


def new_game(seed: int = 0, players: int = 2) -> State:
    """Le plateau de départ : deux serpents face à face (ou un seul, en solo)."""
    snakes = (Snake(((2, 10), (3, 10), (4, 10)), RIGHT),)
    if players == 2:
        snakes += (Snake(((17, 9), (16, 9), (15, 9)), LEFT),)
    occupied = {tile for snake in snakes for tile in snake.body}
    return State(snakes, place_fruit(seed, 0, occupied), seed)


def is_over(state: State) -> bool:
    """La partie s'arrête au premier serpent mort, ou au bout de MAX_TURNS tours."""
    return state.turn >= MAX_TURNS or not all(snake.alive for snake in state.snakes)


def winner(state: State) -> int | None:
    """Duel terminé : l'indice du gagnant (0 ou 1), ou None pour un match nul."""
    alive = [i for i, snake in enumerate(state.snakes) if snake.alive]
    if len(alive) == 1:
        return alive[0]
    if not alive:
        return None  # morts au même tour
    # fin du temps : le plus long gagne
    n0, n1 = (len(snake.body) for snake in state.snakes)
    return None if n0 == n1 else (0 if n0 > n1 else 1)


# --- à vous ----------------------------------------------------------------------



def step(state: State, moves: tuple[Direction, ...]) -> State:
    """Joue un tour simultané à partir de l'état de départ."""
    turn = state.turn + 1
    occupied = {tile for snake in state.snakes for tile in snake.body}
    directions = []
    heads = []

    for i, snake in enumerate(state.snakes):
        direction = moves[i]
        if is_reverse(snake.direction, direction):
            direction = snake.direction
        directions.append(direction)
        heads.append(next_head(snake, direction) if snake.alive else None)

    updated_snakes = []
    ate_fruit = False

    for i, snake in enumerate(state.snakes):
        direction = directions[i]
        head = heads[i]
        if head is None :
            updated_snakes.append(snake)
        elif not in_scope(head) or head in occupied or heads.count(head) > 1:
            updated_snakes.append(Snake(snake.body, direction, alive=False))
        elif head == state.fruit :
            updated_snakes.append(Snake(snake.body + (head,), direction))
            ate_fruit = True
        else:
            updated_snakes.append(Snake(snake.body[1:] + (head,), direction))

    fruit = state.fruit
    if ate_fruit:
        occupied_after = {tile for snake in updated_snakes for tile in snake.body}
        fruit = place_fruit(state.seed, turn, occupied_after)

    return State(tuple(updated_snakes), fruit, state.seed, turn)