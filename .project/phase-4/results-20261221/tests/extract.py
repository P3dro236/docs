"""Print the first fenced block of an article that contains a marker. usage: extract.py ARTICLE LANG MARKER"""
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
print(next(b for b in re.findall(rf"^```{sys.argv[2]}\n(.*?)^```", text, re.S | re.M) if sys.argv[3] in b), end="")
