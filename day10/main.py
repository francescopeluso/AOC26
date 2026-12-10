from collections import deque
from heapq import heappop, heappush
from itertools import combinations
from math import inf, prod


def read_input(path: str = 'input.txt') -> list[list[str]]:
  with open(path, "r") as f:
    return [region.splitlines() for region in f.read().strip().split('\n\n') if region.strip()]


def shelter_robots(paths: set, robots: set, shelters: set) -> int:
  if len(robots) > len(shelters):
    raise ValueError('not enough reachable shelters for the robots')

  # bfs finds the fewest moves, with each state storing the occupied positions
  start = frozenset(robots)
  distances = {start: 0}
  pending = [start]
  for positions in pending:
    if positions <= shelters:
      return distances[positions]
    for r, c in positions:
      for neighbor in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
        if neighbor not in paths or neighbor in positions:
          continue
        # one instruction moves one robot, leaving all the others where they are
        next_positions = (positions - {(r, c)}) | {neighbor}
        if next_positions not in distances:
          distances[next_positions] = distances[positions] + 1
          pending.append(next_positions)
  raise ValueError('cannot move every robot onto a shelter')


def connected_paths(paths: set, start: tuple[int, int]) -> set:
  component = {start}
  pending = [start]
  for r, c in pending:
    for neighbor in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
      if neighbor in paths and neighbor not in component:
        component.add(neighbor)
        pending.append(neighbor)
  return component


def broadcast_search(paths: set, robots: set, shelters: set) -> int:
  # shared mazes need to keep track of collisions as well as walls
  start = frozenset(robots)
  distances = {start: 0}
  pending = deque([start])
  while pending:
    positions = pending.popleft()
    if positions <= shelters:
      return distances[positions]
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
      moved = set(positions)
      # move the front robots first, so others can follow into vacated tiles
      ordered = sorted(positions, key=lambda p: p[0] * dr + p[1] * dc, reverse=True)
      for r, c in ordered:
        neighbor = (r + dr, c + dc)
        if neighbor in paths and neighbor not in moved:
          moved.remove((r, c))
          moved.add(neighbor)
      next_positions = frozenset(moved)
      if next_positions not in distances:
        distances[next_positions] = distances[positions] + 1
        pending.append(next_positions)
  raise ValueError('cannot move every robot onto a shelter in broadcast mode')


def pair_distances(first: list, second: list, shelters_a: set, shelters_b: set) -> list:
  # work backwards from the shelters to find exact distances for two robots
  width = len(second[0])
  distances = [inf] * (len(first[0]) * width)
  pending = deque()
  for a in shelters_a:
    for b in shelters_b:
      state = a * width + b
      distances[state] = 0
      pending.append(state)

  while pending:
    state = pending.popleft()
    a, b = divmod(state, width)
    for previous_a, previous_b in zip(first, second):
      for pa in previous_a[a]:
        for pb in previous_b[b]:
          previous = pa * width + pb
          if distances[previous] == inf:
            distances[previous] = distances[state] + 1
            pending.append(previous)
  return distances


def min_instructions(region: list[str]) -> int:
  paths = {(r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile != '#'}
  robots = {(r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile == '@'}
  shelters = {(r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile == 'S'}

  # disconnected mazes can be solved separately, then their move counts added
  total = 0
  while robots:
    start = next(iter(robots))
    component = connected_paths(paths, start)
    total += shelter_robots(component, robots & component, shelters & component)
    robots -= component
  return total


def min_broadcast_instructions(region: list[str]) -> int:
  paths = {(r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile != '#'}
  robots = sorted((r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile == '@')
  shelters = {(r, c) for r, row in enumerate(region) for c, tile in enumerate(row) if tile == 'S'}
  if len(robots) < 2:
    return min_instructions(region)
  if len(robots) > len(shelters):
    raise ValueError('not enough shelters for the robots')

  moves, reverse, starts, targets = [], [], [], []
  for robot in robots:
    component = connected_paths(paths, robot)
    if sum(other in component for other in robots) > 1:
      return broadcast_search(paths, set(robots), shelters)

    # number each maze's cells so a group state is just a tuple of cell indices
    cells = sorted(component)
    indices = {cell: i for i, cell in enumerate(cells)}
    goals = {indices[cell] for cell in component & shelters}
    if not goals:
      raise ValueError('a robot has no reachable shelter')
    starts.append(indices[robot])
    targets.append(goals)

    # blocked moves stay in place, including when a robot is already sheltered
    transitions = [[indices.get((r + dr, c + dc), i) for i, (r, c) in enumerate(cells)]
                   for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))]
    previous = [[[] for _ in cells] for _ in range(4)]
    for direction, move in enumerate(transitions):
      for source, destination in enumerate(move):
        previous[direction][destination].append(source)
    moves.append(transitions)
    reverse.append(previous)

  # every pair must reach its shelters, so the largest pair distance is a lower bound
  pairs = []
  for i, j in combinations(range(len(robots)), 2):
    distances = pair_distances(reverse[i], reverse[j], targets[i], targets[j])
    pairs.append((i, j, len(moves[j][0]), distances))

  def estimate(positions):
    return max(distances[positions[i] * width + positions[j]] for i, j, width, distances in pairs)

  # a* uses that bound to find a shortest sequence without exploring every state
  start = tuple(starts)
  bound = estimate(start)
  if bound == inf:
    raise ValueError('cannot move every robot onto a shelter in broadcast mode')
  costs = {start: 0}
  pending = [(bound, 0, start)]
  while pending:
    _, negative_steps, positions = heappop(pending)
    steps = -negative_steps
    if costs[positions] != steps:
      continue
    if all(position in goals for position, goals in zip(positions, targets)):
      return steps
    for direction in range(4):
      next_positions = tuple(move[direction][position] for move, position in zip(moves, positions))
      next_steps = steps + 1
      if next_steps < costs.get(next_positions, inf):
        bound = estimate(next_positions)
        if bound != inf:
          costs[next_positions] = next_steps
          heappush(pending, (next_steps + bound, -next_steps, next_positions))
  raise ValueError('cannot move every robot onto a shelter in broadcast mode')


if __name__ == "__main__":
  regions = read_input()

  # first part
  instructions = [min_instructions(region) for region in regions]
  print(f"PART 1: {prod(instructions)}")

  # second part
  instructions = [min_broadcast_instructions(region) for region in regions]
  print(f"PART 2: {prod(instructions)}")
