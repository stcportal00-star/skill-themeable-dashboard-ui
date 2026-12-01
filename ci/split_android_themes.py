"""Split the generated themes.xml (two <resources> blocks marked by comments) into res/values and res/values-night.

Usage: python3 split_android_themes.py themes.xml app/src/main/res
"""
import os
import re
import sys

src, res = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf8").read()
parts = re.split(r"<!-- res/(values|values-night)/themes.xml -->", text)  # ['', 'values', block, 'values-night', block]
for i in range(1, len(parts), 2):
    folder = os.path.join(res, parts[i])
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "themes.xml"), "w", encoding="utf8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n' + parts[i + 1].strip() + "\n")
print("wrote", ", ".join(parts[1::2]))
