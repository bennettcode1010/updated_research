import json


# === Type hub definitions for 8x8 grids ===

# Configuration 1
type_hubs_8x8_1 = {
    10: ("forest", 16),
    15: ("grassland", 16),
    37: ("farmland", 16),
    28: ("city", 8),
    42: ("grassland", 8),
    40: ("forest", 8)#,
    #79: ("city", 11)#,
    #120: ("grassland", 20),
    #116: ("farmland", 15),
}

# Configuration 2
type_hubs_8x8_2 = {
    10: ("forest", 16),
    15: ("grassland", 16),
    37: ("farmland", 12),
    5:  ("city", 8),
    41: ("grassland", 8),
    40: ("forest", 8),
    60: ("city", 5)#,
    #79: ("city", 11)#,
    #120: ("grassland", 20),
    #116: ("farmland", 15),
}

# Configuration 3
type_hubs_8x8_3 = {
    10: ("grassland", 16),
    15: ("forest", 16),
    41: ("farmland", 12),
    28:  ("city", 10),
    60: ("forest", 8),
    40: ("farmland", 8),
    }

# Configuration 4
type_hubs_8x8_4 = {
    10: ("forest", 10),
    15: ("city", 6),
    57: ("city", 6),
    28: ("grassland", 16),
    60: ("farmland", 16),
    40: ("forest", 11)
    }

# Configuration 5
type_hubs_8x8_5 = {
    10: ("grassland", 12),
    #43: ("city", 4),
    37: ("city", 8),
    50: ("forest", 12),
    32: ("grassland", 12),
    60: ("farmland", 12),
    15: ("forest", 12)
    }


# === Type hub definitions for 10x10 grids ===

# Configuration 1
type_hubs_10x10_1 = {
    10: ("farmland", 24),
    83: ("farmland", 24),
    #43: ("city", 4),
    65: ("city", 10),
    50: ("forest", 24),
    42: ("forest", 24),
    32: ("grassland", 24),
    60: ("grassland", 24),
    15: ("forest", 24)
    }

# Configuration 2
type_hubs_10x10_2 = {
    10: ("city", 8),
    64: ("city", 6),
    50: ("forest", 20),
    42: ("farmland", 24),
    32: ("grassland", 24),
    88: ("grassland", 24),
    15: ("forest", 24),
    97: ("forest", 24)
    }


'''

def save_landscape_to_json(type_hubs_raw,k,n, filename):
    # Convert keys to strings so they work in JSON
    type_hubs_raw_str_keys = {str(k): v for k, v in type_hubs_raw.items()}
    if k == 10:
        if n == 1:
            
    data = {
        "type_hubs_raw": type_hubs_raw_str_keys
    }

    with open(filename, "w") as f:
        json.dump(data, f, indent=2)

    print(f"Saved {filename}")

save_landscape_to_json(type_hubs_8x8_1, "landscape_8x8_1.json")
save_landscape_to_json(type_hubs_8x8_2, "landscape_8x8_2.json")
save_landscape_to_json(type_hubs_8x8_3, "landscape_8x8_3.json")
save_landscape_to_json(type_hubs_8x8_4, "landscape_8x8_4.json")
save_landscape_to_json(type_hubs_8x8_5, "landscape_8x8_5.json")
save_landscape_to_json(type_hubs_10x10_1, "landscape_10x10_1.json")
save_landscape_to_json(type_hubs_10x10_2, "landscape_10x10_2.json")

'''
