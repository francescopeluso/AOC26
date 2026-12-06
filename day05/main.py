def read_input(path: str = "./input.txt") -> list[str]:
  with open(path, "r") as f:
    return f.read().split()


def press(value: int, button: str) -> int:
  button = button[1:-1]
  
  if button.startswith('*'):
    return value * int(button[1:])
  
  if button.startswith('/'):
    return value // int(button[1:])
  
  if '->' in button:
    a, b = button.split('->')
    return int(str(value).replace(a, b))
  
  if button == 'oct':
    return int(format(value, 'o'))
  
  if button == 'bksp':
    return value // 10
  
  return int(str(value) + button)


if __name__ == '__main__':
  buttons = read_input()
  possible_values = {0}
  
  # part one
  # each round includes values reachable with one more press
  for _ in range(3):
    possible_values |= {press(value, button) for value in possible_values for button in buttons}
  print(f"Total: {sum(possible_values)}")

  # part two
  possible_values = {0}
  pending = [0]
  while pending:
    value = pending.pop()
    for button in buttons:
      next_value = press(value, button)
      if next_value < 10000 and next_value not in possible_values:
        possible_values.add(next_value)
        pending.append(next_value)
        
  print(f"Total (part two): {sum(possible_values)}")
