def read_input(path: str = "./input.txt") -> list[str]:
  # read the connections, ignoring empty lines
  with open(path, "r") as f:
    return [line.strip() for line in f.readlines() if line.strip()]


def distances(lights: dict, start: str) -> dict:
  # use bfs to find how many wires we need to cross to reach each light
  # the graph is unweighted, so bfs finds shortest paths in o(v + e)
  # pending works as a fifo queue, while result also keeps track of visited nodes
  result = {start: 0}
  pending = [start]
  for light in pending:
    for neighbor in lights[light]:
      if neighbor not in result:
        result[neighbor] = result[light] + 1
        pending.append(neighbor)
  return result


def locate(lights: dict, anchors: dict, target: str) -> tuple[int, int]:
  # need to find the orientation that puts the known lights in the right places
  # then use it to get the coordinates of the light we are looking for
  # corners are the only nodes with degree 2 in the square grid
  corners = [light for light in lights if len(lights[light]) == 2]
  origin = next(iter(anchors))

  # each pair of adjacent corners gives one of the eight orientations
  for corner_a in corners:
    dist_a = distances(lights, corner_a)
    # the farthest node is the opposite corner, at a distance of two sides
    side = max(dist_a.values()) // 2
    for corner_b in corners:
      if dist_a[corner_b] != side:
        continue
      dist_b = distances(lights, corner_b)

      positions = {}
      for light in list(anchors) + [target]:
        # grid distances are manhattan distances: horizontal + vertical steps
        # dist_a = x + y, dist_b = side - x + y
        x = (dist_a[light] - dist_b[light] + side) // 2
        y = dist_a[light] - x
        positions[light] = (x, y)

      # move the grid so that the first known light is in the right place
      dx = anchors[origin][0] - positions[origin][0]
      dy = anchors[origin][1] - positions[origin][1]

      # check if the other known lights also end up where they should
      valid = True
      for light in anchors:
        x, y = positions[light]
        if (x + dx, y + dy) != anchors[light]:
          valid = False
          break

      if valid:
        x, y = positions[target]
        return x + dx, y + dy
  raise ValueError('anchors do not match the grid')


if __name__ == '__main__':
  # part one
  # adjacency sets represent an undirected graph, so add every edge both ways
  lights = {}
  for line in read_input():
    light, neighbors = line.split('-')
    lights.setdefault(light, set())
    for neighbor in filter(None, neighbors.split(',')):
      lights[light].add(neighbor)
      lights.setdefault(neighbor, set()).add(light)

  remaining = set(lights)
  # remove the outer border until only the center remains
  # in each remaining square, border nodes have degree < 4, internal nodes have degree 4
  while len(remaining) > 1:
    remaining -= {light for light in remaining if len(lights[light] & remaining) < 4}
  print(f"Middle light: {remaining.pop()}")

  # part two
  anchors = {'1': (47, 30), '2': (29, 59), '3': (56, 35)}
  x, y = locate(lights, anchors, '2026')
  print(f"Light 2026: {x},{y}")
