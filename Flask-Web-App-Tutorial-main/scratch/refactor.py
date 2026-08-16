import os
import re

VIEWS_PATH = r"c:\Users\hp\Documents\bethel\Flask-Web-App-Tutorial-main\Flask-Web-App-Tutorial-main\website\views.py"

with open(VIEWS_PATH, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update imports
content = re.sub(
    r"from \.models import Note, User, Qualitative_enumerators, Quantitative_enumerators, Supervisors, Coordinators, Projects, Teams",
    r"from .models import Note, User, Personnel, Projects, Teams",
    content
)

# 2. Update .query occurrences
replacements = [
    (r"Qualitative_enumerators\.query", r"Personnel.query.filter_by(role='qualitative_enumerator')"),
    (r"Quantitative_enumerators\.query", r"Personnel.query.filter_by(role='quantitative_enumerator')"),
    (r"Supervisors\.query", r"Personnel.query.filter_by(role='supervisor')"),
    (r"Coordinators\.query", r"Personnel.query.filter_by(role='coordinator')"),
]

for old, new in replacements:
    content = re.sub(old, new, content)

# 3. Update the `model = Qualitative_enumerators` assignments
content = re.sub(
    r"model = Qualitative_enumerators\n",
    r"model = Personnel\n                role = 'qualitative_enumerator'\n",
    content
)
content = re.sub(
    r"model = Quantitative_enumerators\n",
    r"model = Personnel\n                role = 'quantitative_enumerator'\n",
    content
)
content = re.sub(
    r"model = Supervisors\n",
    r"model = Personnel\n                role = 'supervisor'\n",
    content
)
content = re.sub(
    r"model = Coordinators\n",
    r"model = Personnel\n                role = 'coordinator'\n",
    content
)

# Fix get_by_region, get_by_lang functions which use `model.query`
content = re.sub(
    r"def get_by_region\(reg_input,model\):(.*?)out = model\.query\.filter\(\n\s*model\.region\.ilike",
    r"def get_by_region(reg_input, model, role=None):\1out = model.query.filter_by(role=role).filter(\n        model.region.ilike",
    content,
    flags=re.DOTALL
)

content = re.sub(
    r"out = model\.query\.all\(\)",
    r"if role:\n        out = model.query.filter_by(role=role).all()\n    else:\n        out = model.query.all()",
    content
)

content = re.sub(
    r"out_reg = get_by_region\(region,model\)",
    r"out_reg = get_by_region(region, model, role)",
    content
)

content = re.sub(
    r"out_lang = get_by_lan\(lang_all,model\)",
    r"out_lang = get_by_lan(lang_all, model, role)",
    content
)

content = re.sub(
    r"def get_by_lan\(lan_input,model\):(.*?)out = model\.query\.filter\(\n\s*model\.language\.ilike",
    r"def get_by_lan(lan_input, model, role=None):\1out = model.query.filter_by(role=role).filter(\n        model.language.ilike",
    content,
    flags=re.DOTALL
)

with open(VIEWS_PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print("views.py updated successfully.")
