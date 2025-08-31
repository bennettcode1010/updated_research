import json

with open("8x8_easy_1.json", "r") as f:
    data = json.load(f)

trimmed = {}

for name, entry in data.items():
    trimmed[name] = {
        "optimal": entry["selected"],   # or keep the key name as "selected"
        "types": entry["types"],
        "utilities": entry["utilities"],
        "budget": entry["B"],
        "opt_util":entry["diff_opt_vs_greedy1"]["utils_for_opt_and_greedy"]["optimal"]
        
    }

with open("8x8_easy_1_trimmed.json", "w") as f:
    json.dump(trimmed, f, indent=2)
