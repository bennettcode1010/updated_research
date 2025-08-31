from hexalattice.hexalattice import create_hex_grid
from math import sqrt
import random
from newcorridordata import start, end, k, ARCS, make_neighbors, NODES
from bfsroads import bfs_city_connection
#from landscape_presets import type_hubs_8x8_2 as type_hubs_raw
from randtypehubs import type_hubs
import json
import os
from corridor_presets import corridor_8x8_1 as corridor
from collections import deque

k = corridor["k"]
start = corridor["start"]
end = corridor["end"]
N_s = corridor["N_s"]
N_e = corridor["N_e"]
available_cells = [i for i in range(1,k**2+1) if i not in start + end]
land_types =["forest", "grassland", "farmland", "city"]
lts_minus_city = ["forest", "grassland", "farmland"]
neighbors = make_neighbors(ARCS,NODES)

# === Setup ===
def get_hex_centers(k):
    hex_centers, _ = create_hex_grid(nx=k, ny=k, min_diam=0.2, do_plot=False)
    return hex_centers

centers = get_hex_centers(k)
cell_coords = {
    i: (float(coord[0]), float(coord[1]))
    for i, coord in enumerate(centers, start=1)
}



'''
# Load the landscape data
with open("landscape_8x8_preset_1.json") as f:
    data = json.load(f)
    type_hubs_raw = {int(k): tuple(v) for k, v in data["type_hubs_raw"].items()}
'''





# === Hub class ===
class Hub:
    def __init__(self, cell_id, land_type, coords, amount_remaining):
        self.id = cell_id
        self.land_type = land_type
        self.coords = coords  # (x, y)
        self.amount_remaining = amount_remaining

    def get_distance(self, other_coords):
        x1, y1 = self.coords
        x2, y2 = other_coords
        return sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2)
    
    def is_available(self):
        return self.amount_remaining > 0

def switch_cities(neighbors, type_hubs,start,end):
    for hub in type_hubs:
        if hub.land_type == "city":
            for i in neighbors[hub.id]:
                if i in start+end:
                    
                    candidates = []
                    for h in type_hubs:
                        if h.land_type != "city":
                            if neighbors[h.id] not in start+end:
                                candidates.append(h)

                    
                        
                    dif_hub = random.choice(candidates)
    
                    tmp = dif_hub.id
                    dif_hub.id = hub.id
                    hub.id = tmp
                    

def generate_type_hubs(available_cells, land_types, cell_coords):
    #num_additional_clusters = random.randint(0, 4)
    num_additional_clusters = random.randint(1, 4)
    max_city_clusters = 2
    city_cluster_count = 1
    # Max limits per cluster type
    max_limits = {
        "city": 8,
        "forest": 16,
        "grassland": 16,
        "farmland": 14
    }
    '''10x10
    max_limits = {
        "city": 14,
        "forest": 24,
        "grassland": 24,
        "farmland": 22
    }
    '''
    '''12x12
    max_limits = {
        "city": 18,
        "forest": 36,
        "grassland": 36,
        "farmland": 34
    }
    '''
    # Start with one cluster of a random type per cluster
    clusters = [[land_type, 1] for land_type in land_types]
    for i in range(num_additional_clusters):
        land_type = random.choice(land_types)
        if land_type == "city":
            if city_cluster_count >= max_city_clusters:
                land_type = random.choice(lts_minus_city)
            else:
                city_cluster_count += 1
        clusters.append([land_type, 1])  # [land_type, amount]

    remaining = len(available_cells) - len(clusters)

    # Fill remaining quotas while respecting limits
    for _ in range(remaining):
        eligible_indexes = []
        for i, (land_type, amount) in enumerate(clusters):
            if amount < max_limits[land_type]:
                eligible_indexes.append(i)
        if not eligible_indexes:
            break
        chosen_index = random.choice(eligible_indexes)
        clusters[chosen_index][1] += 1

    total_clusters = len(clusters)
    hub_ids = random.sample(available_cells, k=total_clusters)

    type_hubs = []
    for i, (land_type, amount) in enumerate(clusters):
        hub = Hub(
            cell_id=hub_ids[i],
            land_type=land_type,
            coords=cell_coords[hub_ids[i]],
            amount_remaining=amount
        )
        type_hubs.append(hub)

    return type_hubs




type_hubs = generate_type_hubs(available_cells, land_types, cell_coords)



def new_assign_types_by_bfs_all_in_deque(hubs, neighbors, start, end):
    assigned = {}
    habitat_cells = set(start+end)
    # Set start/end to habitat
    for i in habitat_cells:
        assigned[i] = "habitat"
    safe_type_for_no_city = random.choice(["forest", "grassland", "farmland"])
    no_city_cells = set()
    for n in neighbors:
        for neigh in neighbors[n]:
            if neigh in habitat_cells:
               no_city_cells.add(n)
    # Mark hubs and initialize queue
    queue = deque()
    hub_map = {}

    for hub in hubs:
        #if hub.id in no_city_cells:
            #hub.land_type = safe_type_for_no_city
        assigned[hub.id] = hub.land_type
        hub.amount_remaining -= 1
        queue.append(hub.id)
        hub_map[hub.id] = hub  # Track which hub each node belongs to

    # BFS from all hubs together
    while queue:
        current = queue.popleft()
        current_hub = hub_map.get(current)

        # If this node came from a hub, allow it to expand
        if current_hub.amount_remaining <= 0:
            continue
        
        for neighbor in neighbors[current]:
            if neighbor not in assigned:
                land_to_assign = current_hub.land_type
                if land_to_assign == "city" and neighbor in no_city_cells:
                        assigned_neighbor_types = [assigned[n] for n in neighbors[neighbor] if n in assigned and assigned[n] not in ["city", "habitat"]]
    
                        if assigned_neighbor_types:
                            land_to_assign = random.choice(assigned_neighbor_types)
                        else:
                            land_to_assign = "forest"


                assigned[neighbor] = land_to_assign
                current_hub.amount_remaining -= 1
                queue.append(neighbor)
                hub_map[neighbor] = current_hub  # Assign it to same hub

                if current_hub.amount_remaining <= 0:
                    break

    # Fallback: assign unassigned cells
    all_cells = set(neighbors.keys())
    unassigned = [cell for cell in all_cells if cell not in assigned]

    for cell in unassigned:
        # Grab all assigned neighbor types
        neighbor_types = [
            assigned[n] for n in neighbors[cell]
            if n in assigned and assigned[n] != "habitat"
        ]

        # If the cell is in a no-city zone, avoid city neighbors if possible
        if cell in no_city_cells:
            # Try to get non-city neighbors only
            non_city_neighbors = [t for t in neighbor_types if t != "city"]

            if non_city_neighbors:
                land_type = random.choice(non_city_neighbors)
            else:
                # No assigned neighbors at all
                land_type = "forest"
        else:
            if neighbor_types:
                land_type = random.choice(neighbor_types)
            else:
                land_type = "forest"

        assigned[cell] = land_type

    return dict(sorted(assigned.items()))

def has_pure_forest_path(types, ARCS, NODES, N_s, N_e):
    """Return True if there is a start→end path using ONLY forest cells in between."""
    neighbors = make_neighbors(ARCS, NODES)
    queue = deque()
    visited = set()

    # enqueue all starts (they are 'habitat', but that's fine as the entry point)
    for s in N_s:
        queue.append(s)
        visited.add(s)

    while queue:
        cur = queue.popleft()
        if cur in N_e:    # reached habitat end through forests
            return True
        for nb in neighbors[cur]:
            if nb not in visited:
                if nb in N_e:
                    # allow jumping into end habitat
                    visited.add(nb)
                    queue.append(nb)
                elif types.get(nb) == "forest":
                    # continue only through forest
                    visited.add(nb)
                    queue.append(nb)
    return False

def too_many_cities(types, threshold):
    total = len(types)
    city_count = sum(1 for t in types.values() if t == "city")
    ratio = city_count / total if total > 0 else 0
    return ratio >= threshold

# === Generate utility scores ===
def generate_utilities(cell_types,ARCS,NODES):
    type_rank = {
        "forest": 4,
        "grassland": 3,
        "farmland": 2,
        "city": 1,
        "habitat": 5,
        "road": 1
    }
    utilities = {}
    for i, t in cell_types.items():
        if t == "forest":
            utilities[i] = random.randint(80, 100)
        elif t == "grassland":
            utilities[i] = random.randint(60, 80)
        elif t == "farmland":
            utilities[i] = random.randint(40, 60)
        elif t == "city":
            utilities[i] = random.randint(0, 20)
        elif t == "road":
            utilities[i] = random.randint(0, 20)
        else:
            utilities[i] = 0
    
            
    neighbors = make_neighbors(ARCS,NODES)
    for i, t in cell_types.items():
        if t in ["habitat"]:
            continue

        own_rank = type_rank[t]
        neighbor_utils = []
        for j in neighbors[i]:
            neighbor_type = cell_types[j]
            neighbor_rank = type_rank[neighbor_type]

            if (t == "city" and neighbor_type == "road") or (t == "road" and neighbor_type == "city"):
                continue

            if neighbor_rank < own_rank:
                neighbor_utils.append(utilities[j])

        if neighbor_utils:
            #avg = (utilities[i] + sum(neighbor_utils))/ (len(neighbor_utils)+1)
            avg = (utilities[i] + (sum(neighbor_utils)/len(neighbor_utils)))/2
            utilities[i] = round(avg)
        
        
    return utilities

# ----- generation loop (keeps only valid instances)
NUM_RUNS = 100
MAX_ATTEMPTS = 1000
threshold = .4
landscapes = {}
idx = 1
attempts = 0

while len(landscapes) < NUM_RUNS and attempts < MAX_ATTEMPTS:
    attempts += 1
    # Generate new hubs each time
    type_hubs = generate_type_hubs(available_cells, land_types, cell_coords)
    switch_cities(neighbors, type_hubs,start,end)
    # Assign land types
    types = new_assign_types_by_bfs_all_in_deque(type_hubs, neighbors, start, end)
    # Add road corridor
    city_road = bfs_city_connection(types, ARCS, NODES)
    for cell in city_road:
        if types[cell] not in ["city", "habitat"]:
            types[cell] = "road"
    #validate
    if too_many_cities(types,threshold):
        continue
    if has_pure_forest_path(types,ARCS,NODES,N_s,N_e):
        continue
    # Generate utilities
    utilities = generate_utilities(types, ARCS, NODES)

    # Save this run's data
    landscapes[f"landscape_{idx}"] = {
        "types": types,
        "utilities": utilities,
        "hub_ids": [hub.id for hub in type_hubs],
        "hub_types": [hub.land_type for hub in type_hubs],
        "k" : k,
        "start" : start,
        "end" : end
    }
    idx+=1

# Save all to JSON
with open("8x8_1_easy.json", "w") as f:
    json.dump(landscapes, f, indent=2)

