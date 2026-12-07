#trinôme LUC LESPARRE, SEAN BELLAMY, PAUL FRITSCH--FONTANGES 

"""T3 – votre bot : il reçoit l'état de la partie, et répond une direction.

Binôme : (vos deux noms ici)

L'arène appelle move(state, me) à chaque tour ; `me` est l'indice de votre
serpent dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
    current_direction = state.snakes[me].direction
    moves = [snake.direction for snake in state.snakes]
    safe = []

    for direction in DIRECTIONS:
        if is_reverse(current_direction, direction):
            continue

        moves[me] = direction
        after = step(state, tuple(moves))
        if after.snakes[me].alive:
            safe.append(direction)

    return safe


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre.

    En solo, ce sont les mêmes que safe_moves.
    """
    safe = safe_moves(state, me)
    if len(state.snakes) == 1:
        return safe

    other_snake = 1 - me
    moves = [snake.direction for snake in state.snakes]
    sure = []

    for direction in safe:
        moves[me] = direction
        survives_every_reply = True
        for reply in DIRECTIONS:
            moves[other_snake] = reply
            after = step(state, tuple(moves))
            if not after.snakes[me].alive:
                survives_every_reply = False
        if survives_every_reply:
            sure.append(direction)

    return sure


def neighbours(state: State, tile: Tile) -> list[tuple[Direction, Tile]]:
    """Les cases libres voisines de `tile`, avec la direction pour y aller."""
    obstacles = {t for snake in state.snakes for t in snake.body}
    result = []
    for d in DIRECTIONS:
        nxt = (tile[0] + d[0], tile[1] + d[1])
        if in_scope(nxt) and nxt not in obstacles:
            result.append((d, nxt))
    return result


def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur)."""
    dist = {start: 0}
    queue = deque([start])

    while len(queue) > 0:
        tile = queue.popleft()
        for d, neighbour in neighbours(state, tile):
            if neighbour not in dist:
                dist[neighbour] = dist[tile] + 1
                queue.append(neighbour)

    return dist


def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de `start` à `goal`, ou None."""
    queue = deque()
    queue.append((start, None))
    visited = {start : True}

    while len(queue) > 0:
        tile, first_direction = queue.popleft()
        if tile == goal:
            return first_direction

        for direction, neighbour in neighbours(state, tile):
            if neighbour not in visited:
                visited[neighbour]=True
                first_move = direction if first_direction is None else first_direction
                queue.append((neighbour, first_move))

    return None


def move(state: State, me: int) -> Direction:
    snake = state.snakes[me]
    choices = sure_moves(state, me)
    if len(choices) == 0:
        choices = safe_moves(state, me)
    if len(choices) == 0:
        return snake.direction

    towards_fruit = first_step(state, snake.head(), state.fruit)
    if towards_fruit in choices:
        return towards_fruit
    return choices[0]
