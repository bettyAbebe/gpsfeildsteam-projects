import os
import re

VIEWS_PATH = r"c:\Users\hp\Documents\bethel\Flask-Web-App-Tutorial-main\Flask-Web-App-Tutorial-main\website\views.py"

with open(VIEWS_PATH, 'r', encoding='utf-8') as f:
    lines = f.readlines()

new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    match = re.match(r"^(\s*)if role:\s*$", line)
    if match and i + 3 < len(lines):
        spaces = match.group(1)
        new_lines.append(line)
        new_lines.append(spaces + "    out = model.query.filter_by(role=role).all()\n")
        new_lines.append(spaces + "else:\n")
        new_lines.append(spaces + "    out = model.query.all()\n")
        i += 4
    else:
        new_lines.append(line)
        i += 1

with open(VIEWS_PATH, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Indentation fixed.")
