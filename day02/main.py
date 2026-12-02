from collections import Counter

def read_input(path: str = "./input.txt") -> list[str]:
  with open(path, "r") as f:
    return [char for line in f for char in line.strip()]
    
    
if __name__ == "__main__":
  
  # this is the "periodic" path that repeats every 6 colors
  path = "roygbv"
  instructions = read_input()
  
  # first part
  distance = 0
  idx = 0       # start from first char of path
  
  for instr in instructions:
    # how many steps to reach next char in path??
    while True:
      idx = (idx + 1) % len(path)   # current waypoint does not count
      distance += 1
      if path[idx] == instr:
        break 
  
  print(f"Distance: {distance}")
  
  # second part
  remaining = Counter(instructions) # so that I can keep track of how many of each color we still need to visit
  
  # reset position and distance
  distance = 0
  idx = 0

  for _ in instructions:
    for steps in range(len(path), 0, -1):
      next_idx = (idx + steps) % len(path)
      color = path[next_idx]
      if remaining[color] > 0:
        remaining[color] -= 1
        distance += steps
        idx = next_idx
        break

  print(f"Rearranged distance: {distance}")
