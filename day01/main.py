

def read_input(path: str = "./input.txt") -> dict:
  occurrences = {}
  with open(path, "r") as f:
    for line in f:
      line = line.strip()
      occurrences[line] = occurrences.get(line, 0) + 1
  return occurrences
    
if __name__ == "__main__":
  
  # first part
  occurrences = read_input()
  top_three = sorted(occurrences.items(), key=lambda x: x[1], reverse=True)[:3]
  prod = 1
  for id, count in top_three:
    prod *= int(id)
  print(f"Top three IDs: {top_three}")
  print(f"Product of counts: {prod}\n")
  
  # second part
  least_three = sorted(occurrences.items(), key=lambda x: x[1])[:3]
  prod_least = 1
  for id, count in least_three:
    prod_least *= int(id)
  print(f"Least three IDs: {least_three}")
  print(f"Product of least counts: {prod_least}")