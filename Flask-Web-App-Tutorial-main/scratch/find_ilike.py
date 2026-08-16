import re

with open('website/views.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("FINDING like/ilike queries on Projects")
for i, line in enumerate(lines):
    if 'Projects' in line or 'supervisors' in line or 'enumerators' in line:
        if 'like' in line.lower() or 'contains' in line.lower():
            print(f"Line {i+1}: {line.strip()}")
            # Print context
            for j in range(max(0, i-2), min(len(lines), i+3)):
                if j != i:
                    print(f"  CTX {j+1}: {lines[j].strip()}")
