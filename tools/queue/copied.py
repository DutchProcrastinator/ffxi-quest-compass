"""Sentences of our step texts that share 10 words in a row with BG Wiki's."""
import json,re,sys
words=lambda s: re.findall(r"[a-z0-9']+",s.lower())
grams=lambda ws: {tuple(ws[i:i+10]) for i in range(len(ws)-9)}
def strings(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o,list):
        for v in o: yield from strings(v)
for i in sys.argv[1:]:
    try: w=set().union(*[grams(words(s)) for s in strings(json.load(open(f"bg-wiki/{i}.json")))])
    except FileNotFoundError: continue
    for n,st in enumerate(json.load(open(f"quests/{i}.json"))["steps"]):
        for s in re.split(r"(?<=\.) (?=[A-Z])",st.get("text","")):
            if grams(words(s))&w: print(i,n,"|",s)
