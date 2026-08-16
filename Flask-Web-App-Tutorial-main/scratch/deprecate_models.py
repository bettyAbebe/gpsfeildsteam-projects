import re

MODELS_PATH = r"c:\Users\hp\Documents\bethel\Flask-Web-App-Tutorial-main\Flask-Web-App-Tutorial-main\website\models.py"

with open(MODELS_PATH, 'r', encoding='utf-8') as f:
    content = f.read()

replacements = [
    (r"class Qualitative_enumerators\(db\.Model\):", r"class Qualitative_enumerators_deprecated(db.Model):\n    __tablename__ = 'qualitative_enumerators_deprecated'"),
    (r"class Quantitative_enumerators\(db\.Model\):", r"class Quantitative_enumerators_deprecated(db.Model):\n    __tablename__ = 'quantitative_enumerators_deprecated'"),
    (r"class Supervisors\(db\.Model\):", r"class Supervisors_deprecated(db.Model):\n    __tablename__ = 'supervisors_deprecated'"),
    (r"class Coordinators\(db\.Model\):", r"class Coordinators_deprecated(db.Model):\n    __tablename__ = 'coordinators_deprecated'"),
]

for old, new in replacements:
    content = re.sub(old, new, content)

with open(MODELS_PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print("Models renamed successfully.")
