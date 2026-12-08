from math import isqrt

def read_input(path: str = "./input.txt") -> list[str]:
  with open(path, "r") as f:
    return [line.strip().split(': ')[1] for line in f.readlines()]

def extend_string(seed: str, start_idx: int, length: int) -> str:
  # extending the string long enough
  min_length = start_idx + length
  i, j, step = 0, len(seed), 1
  extended = seed

  while len(extended) < min_length:
    extended += extended[i:i+step][::-1]
    # print(f"Step {step}: {extended}")
    i += 1
    j += 1
    step += 1
    
  # print(f"\nFINAL EXTENDED: {extended}")
  password = extended[start_idx-1:start_idx+length-1]
  return password

def find_password(seed: str, start_idx: int, length: int) -> str:
  # tracing each character back to the seed instead of building the whole string
  if len(seed) == 1:
    return seed * length

  password = []
  for index in range(start_idx - 1, start_idx + length - 1):
    while index >= len(seed):
      # after step k the total length is len(seed) + k * (k + 1) // 2
      step = (isqrt(8 * (index - len(seed)) + 1) + 1) // 2
      block_start = len(seed) + step * (step - 1) // 2
      # the block reverses the previous substring from step - 1 to 2 * step - 2
      index = 2 * step - 2 - (index - block_start)
    password.append(seed[index])
  return ''.join(password)


if __name__ == "__main__":
  
  seed, start_idx, length = read_input()
  start_idx, length = int(start_idx), int(length)
  
  # first part
  pwd1 = extend_string(seed, start_idx, length)
  print(f"PART 1: {pwd1}")
  
  # second part
  
  # --- too slow, can't brute force it ---
  # at each step, string length increases too much
  # pwd2 = extend_string(seed, start_idx+100000000000000, length)
  # print(f"PART 2: {pwd2}")
  
  # --- solution: find a pattern or mathematical approach ---
  pwd2 = find_password(seed, start_idx + 10**14, length)
  print(f"PART 2: {pwd2}")

  
