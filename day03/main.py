

def read_input(path: str = "./input.txt") -> list[str]:
  forest_map = []
  with open(path, "r") as f:
    for line in f:
      forest_map.append(list(line.strip()))
  return forest_map
  
if __name__ == "__main__":

  forest_map = read_input()

  # first part
  
  # need to find all coordinates of group of four trees ('#') that are
  # in a square shape, of whatever size, and count them
  
  count = 0
  
  for y in range(len(forest_map) - 1):
    for x in range(len(forest_map[y]) - 1):
        for i in range(1, min(len(forest_map) - y, len(forest_map[y]) - x)):
            if (forest_map[y][x] == '#' and
                forest_map[y][x + i] == '#' and
                forest_map[y + i][x] == '#' and
                forest_map[y + i][x + i] == '#'):
              
              
              count += 1
              #print(f"Found square of size {i} at ({x}, {y})")
  
  print(f"Total squares found: {count}")
  
  # second part
  
  # need now to find all squares that could be even "rotated", so the coordinates
  # do not need to be aligned with the grid, but still form a square shape.
  
  trees = {(x, y) for y, row in enumerate(forest_map)
                  for x, cell in enumerate(row) if cell == '#'}
  count = 0

  for x, y in trees:
    for next_x, next_y in trees:
      dx, dy = next_x - x, next_y - y
      # start from the top vertex (top-left for grid-aligned squares)
      # this direction counts each square exacly once
      if dx <= 0 or dy < 0:
        continue

      # Rotate the side vector (dx, dy) by 90 degrees: (-dy, dx).
      if ((x - dy, y + dx) in trees and
          (next_x - dy, next_y + dx) in trees):
        count += 1
              
  print(f"Total squares found (including rotated): {count}")
  

  pass
