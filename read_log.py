import json
import time

p=r"C:\Users\24500\.codex\auth.json"

data=json.load(open(p,encoding="utf8"))

refresh=data["tokens"]["refresh_token"]

print(refresh[:20])
print(refresh[-20:])