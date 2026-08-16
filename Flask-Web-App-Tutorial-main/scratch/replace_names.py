import os
import re

VIEWS_PATH = r"c:\Users\hp\Documents\bethel\Flask-Web-App-Tutorial-main\Flask-Web-App-Tutorial-main\website\views.py"

with open(VIEWS_PATH, 'r', encoding='utf-8') as f:
    content = f.read()

replacements = [
    (r"\bQualitative_enumerators\b", r"Personnel"),
    (r"\bQuantitative_enumerators\b", r"Personnel"),
    (r"\bSupervisors\b", r"Personnel"),
    (r"\bCoordinators\b", r"Personnel"),
]

for old, new in replacements:
    content = re.sub(old, new, content)

with open(VIEWS_PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print("Final replacements complete.")
