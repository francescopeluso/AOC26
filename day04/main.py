def read_input(path: str = "./input.txt") -> list[str]:
  with open(path, "r") as f:
    return [line.strip() for line in f.readlines()]


def min_instructions(barcode: str) -> int:
  for length in range(1, len(barcode) + 1):
    colors = {}
    for i, color in enumerate(barcode):
      if color == '?':
        continue
      # positions with the same remainder must have the same color
      slot = i % length
      if slot in colors and colors[slot] != color:
        break
      colors[slot] = color
    else:
      return length


if __name__ == "__main__":
  barcodes = read_input()
  
  # part one
  req_instructions = sum(min_instructions(barcode) for barcode in barcodes if barcode)
  print(f"Total instructions: {req_instructions}")
  
  # part two
  unique_barcode = ''.join(barcode for barcode in barcodes)   # just join everything lol
  req_instructions = min_instructions(unique_barcode)
  print(f"Total instructions for unique barcode: {req_instructions}")

