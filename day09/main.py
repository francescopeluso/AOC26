from collections import deque
from itertools import combinations
from pathlib import Path

def read_input(path: str = 'input.txt') -> list[str]:
  with open(path, "r") as f:
    return f.read().splitlines()


def repair_board(board: list[str]) -> list[str]:
  # each trace connects in exactly two directions: up, down, left or right
  connections = {
    '|': set('UD'), '-': set('LR'),
    'F': set('DR'), '7': set('DL'),
    'L': set('UR'), 'J': set('UL'),
  }
  directions = [(-1, 0, 'U', 'D'), (1, 0, 'D', 'U'), (0, -1, 'L', 'R'), (0, 1, 'R', 'L')]

  grid = [list(row) for row in board]
  height, width = len(grid), len(grid[0]) if grid else 0
  pending = deque((r, c) for r in range(height) for c in range(width) if grid[r][c] == '.')

  while pending:
    r, c = pending.popleft()
    if grid[r][c] != '.':
      continue

    # known traces pointing here must connect, damaged neighbors might connect
    required, allowed = set(), set()
    for dr, dc, direction, opposite in directions:
      nr, nc = r + dr, c + dc
      if not (0 <= nr < height and 0 <= nc < width):
        continue
      neighbor = grid[nr][nc]
      if neighbor == '.':
        allowed.add(direction)
      elif opposite in connections.get(neighbor, ()):
        allowed.add(direction)
        required.add(direction)

    # keep shapes that include all required connections and no forbidden ones
    candidates = [tile for tile, ends in connections.items() if required <= ends <= allowed]
    if not candidates:
      raise ValueError(f'no possible trace at row {r}, column {c}')
    if len(candidates) != 1:
      continue

    grid[r][c] = candidates[0]
    # recheck adjacent damaged tiles now that this shape is known
    for dr, dc, _, _ in directions:
      nr, nc = r + dr, c + dc
      if 0 <= nr < height and 0 <= nc < width and grid[nr][nc] == '.':
        pending.append((nr, nc))

  return [''.join(row) for row in grid]


def solve_circuit(possible: dict) -> dict | None:
  while True:
    changed = False
    for tile, neighbors in possible.items():
      # a neighbor with only two options must connect to both of them
      required = {neighbor for neighbor in neighbors if len(possible[neighbor]) == 2}
      if len(neighbors) < 2 or len(required) > 2:
        return None
      if len(required) == 2 and neighbors != required:
        for neighbor in neighbors - required:
          possible[neighbor].remove(tile)
        possible[tile] = required
        changed = True
    if changed:
      continue

    # forced connections form paths, whose endpoints cannot close a smaller loop
    remaining = set(possible)
    forbidden = []
    while remaining:
      component = [remaining.pop()]
      endpoints = []
      for tile in component:
        forced = [neighbor for neighbor in possible[tile]
                  if len(possible[tile]) == 2 or len(possible[neighbor]) == 2]
        if len(forced) < 2:
          endpoints.append(tile)
        for neighbor in forced:
          if neighbor in remaining:
            remaining.remove(neighbor)
            component.append(neighbor)

      if not endpoints:
        return possible if len(component) == len(possible) else None
      if len(component) < len(possible) and len(endpoints) == 2:
        a, b = endpoints
        if b in possible[a]:
          forbidden.append((a, b))

    if not forbidden:
      break
    for a, b in forbidden:
      possible[a].remove(b)
      possible[b].remove(a)

  # if deductions stall, try the remaining shapes and backtrack on contradictions
  tile = min((tile for tile in possible if len(possible[tile]) > 2), key=lambda tile: len(possible[tile]))
  required = {neighbor for neighbor in possible[tile] if len(possible[neighbor]) == 2}
  for extra in combinations(sorted(possible[tile] - required), 2 - len(required)):
    chosen = required | set(extra)
    attempt = {tile: neighbors.copy() for tile, neighbors in possible.items()}
    for neighbor in attempt[tile] - chosen:
      attempt[neighbor].remove(tile)
    attempt[tile] = chosen
    result = solve_circuit(attempt)
    if result is not None:
      return result
  return None


def repair_circuit(board: list[str]) -> list[str]:
  connections = {
    '|': {(-1, 0), (1, 0)}, '-': {(0, -1), (0, 1)},
    'F': {(1, 0), (0, 1)}, '7': {(1, 0), (0, -1)},
    'L': {(-1, 0), (0, 1)}, 'J': {(-1, 0), (0, -1)},
    '.': {(-1, 0), (1, 0), (0, -1), (0, 1)},
  }
  moves = {(r, c): connections[tile] for r, row in enumerate(board)
           for c, tile in enumerate(row) if tile != '#'}

  # keep an edge only when both tiles can connect to each other
  possible = {}
  for (r, c), directions in moves.items():
    possible[r, c] = {(r + dr, c + dc) for dr, dc in directions
                      if (-dr, -dc) in moves.get((r + dr, c + dc), ())}

  result = solve_circuit(possible) if possible else None
  if result is None:
    raise ValueError('cannot connect all traces into a single circuit')

  shapes = {frozenset(ends): tile for tile, ends in connections.items() if tile != '.'}
  grid = [list(row) for row in board]
  for (r, c), neighbors in result.items():
    ends = frozenset((nr - r, nc - c) for nr, nc in neighbors)
    grid[r][c] = shapes[ends]
  return [''.join(row) for row in grid]


def print_time(board: list[str]) -> int:
  times = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
  total = 0
  for r, row in enumerate(board):
    for c, tile in enumerate(row):
      # position factor increases by 1 per row and 1000 per column
      total += times.get(tile, 0) * (1 + r + 1000 * c)
  return total


if __name__ == "__main__":
  board = read_input()

  # first part
  repaired = repair_board(board)
  time1 = print_time(repaired)
  print(f"PART 1: {time1}")

  # second part
  repaired = repair_circuit(repaired)
  time2 = print_time(repaired)
  print(f"PART 2: {time2}")
