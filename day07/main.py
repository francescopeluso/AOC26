
import re
from sympy import linsolve, symbols

def read_input(path: str = "./input.txt") -> list[str]:
  with open(path, "r") as f:
    return [line.strip() for line in f.readlines()]
  
def find_coords(known_points: list[tuple[str, tuple[int, int]]], instruction: str) -> tuple[int, int] | None:
  # resolve an instruction only when all its reference points are known
  if "is at" in instruction:
    match = re.search(r"([+-]?\d+),([+-]?\d+)", instruction)
    if match:
      x, y = map(int, match.groups())
      return (x, y)
  elif "from" in instruction:
    match = re.search(r"([+-]?\d+),([+-]?\d+)", instruction)
    if match:
      dx, dy = map(int, match.groups())
      reference_point = instruction.split(' ')[-1]
      ref_coord = next((c for c in known_points if c[0] == reference_point), None)
      if ref_coord:
        ref_x, ref_y = ref_coord[1]
        return (ref_x + dx, ref_y + dy)
  elif "between" in instruction:
    points = instruction.split(' between ', 1)[1].split(' and ')
    if len(points) == 2:
      point1, point2 = points
      ref_coord1 = next((c for c in known_points if c[0] == point1), None)
      ref_coord2 = next((c for c in known_points if c[0] == point2), None)
      if ref_coord1 and ref_coord2:
        x1, y1 = ref_coord1[1]
        x2, y2 = ref_coord2[1]
        return ((x1 + x2) // 2, (y1 + y2) // 2)
  return None


def solve_coords(instructions, target):
  # each point has two unknowns, one for x and one for y
  # turn the instructions into equations and let sympy solve the system
  points = {}
  equations = []
  for instruction in instructions:
    if not instruction:
      continue
    name = instruction.split()[0]
    if 'between' in instruction:
      a, b = instruction.split(' between ', 1)[1].split(' and ')
      terms = [(name, 2), (a, -1), (b, -1)]
      x = y = 0
    else:
      x, y = map(int, re.search(r'([+-]?\d+),([+-]?\d+)', instruction).groups())
      terms = [(name, 1)]
      if 'from' in instruction:
        terms.append((instruction.split()[-1], -1))

    for point, coefficient in terms:
      if point not in points:
        points[point] = symbols(f'{point}_x {point}_y')
    for axis, value in enumerate((x, y)):
      expression = sum(coefficient * points[point][axis] for point, coefficient in terms)
      equations.append(expression - value)

  # linsolve uses gauss-jordan elimination and keeps the results exact
  variables = [coordinate for pair in points.values() for coordinate in pair]
  solutions = linsolve(equations, variables)
  if equations and not solutions:
    raise ValueError('inconsistent instructions')
  if target not in points:
    raise ValueError(f'cannot determine {target} coordinates')
  solution = dict(zip(variables, next(iter(solutions))))
  result = tuple(solution[coordinate] for coordinate in points[target])
  if any(value.free_symbols for value in result):
    raise ValueError(f'cannot determine {target} coordinates')
  return result
  
  
if __name__ == "__main__":
  instructions = read_input()
  
  known_points = []
  
  # first part
  pending = instructions
  
  while pending:
    unresolved = []
    for instruction in pending:
      coords = find_coords(known_points, instruction)
      if coords is None:
        unresolved.append(instruction)
      else:
        name = instruction.split()[0]
        known_points.append((name, coords))

    # unresolved cycles or missing references should not keep the loop running forever
    if len(unresolved) == len(pending):
      break
    pending = unresolved

  shovel = next((coords for name, coords in known_points if name == 'SHOVEL'), None)
  if shovel is None:
    raise ValueError('cannot determine shovel coordinates')
  print(f"SHOVEL: {shovel[0]},{shovel[1]}")
  
  # second part - what the actual fuck? i admit i peeked at a solution to solve this one
  x, y = solve_coords(instructions, 'X')
  print(f"X: {x},{y}")

  
