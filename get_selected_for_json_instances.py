import json
import pyomo.environ as pyo
from newcorridordata import make_square_hex_arcs, make_neighbors
from corridor_presets import corridor_8x8_1 as corridor
import time
from collections import deque


k = corridor["k"]
NODES = list(range(1,k**2+1))
ARCS = make_square_hex_arcs(k)
N_s = corridor["N_s"]
N_e = corridor["N_e"]
start = corridor["start"]
end = corridor["end"]

'''
#Load the full landscape JSON
with open("generated_landscapes_new_bfs_all_in_deque.json", "r") as f:
    data = json.load(f)

for name, entry in data.items():
    
'''


def bfs_for_all(ARCS, NODES,end):
    # Step 3: Build full graph of all arcs
    neighbors = make_neighbors(ARCS, NODES)

    len_paths = {}
    for node in NODES:
        visited = set()
        prev = {}
        queue = deque([node])
        visited.add(node)

        target = None
        while queue:
            current = queue.popleft()
            if current in end:
                target = current
                break
            for neighbor in neighbors[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    prev[neighbor] = current
                    queue.append(neighbor)

    # Step 4: Reconstruct path from city_a to city_b
        path = []
        if target:
            path = [target]
            while path[-1] != node:
                path.append(prev[path[-1]])
        len_paths[node] = len(path)-1
    return len_paths

def greedy_alg(ARCS,NODES,N_s,N_e,start,end,B,utilities):
    #starting in start, pick the neighbor with the greatest utility where the len_path >= B
    #then -1 from the budget, do the same thing till you get to the end
    neighbors = make_neighbors(ARCS,NODES)
    len_paths = bfs_for_all(ARCS, NODES,end)
    
    prev = {}
    visited = set()
    #picking best node to start from
    candidates= {}
    for node in N_s:
        if len_paths[node] <= B+1:
            for neigh in neighbors[node]:
                if len_paths[neigh] <= B:
                    candidates[(node,neigh)] = utilities[neigh]
    if not candidates:
        return [],{}
    (start_node,current) = max(candidates,key=candidates.get)
    prev[current] = start_node
    visited.add(start_node)
    visited.add(current)
    remaining = B - 1

    #going from there greedily
    while current not in N_e and remaining >= 0:
        utils = {}
        for neigh in neighbors[current]:
            if neigh in visited:
                continue
            if len_paths[neigh] <= remaining:
                utils[neigh] = utilities[neigh]
        if not utils:
            return [], {}
        
        next_node = max(utils,key=utils.get)
        prev[next_node] = current
        current = next_node
        visited.add(current)
        remaining -= 1

    if current not in N_e:
        return [], {}
    
    path = [current]
    while path[-1] in prev:
        path.append(prev[path[-1]])
    path.reverse()
    path_dict = {n: 1 if n in path + start + end else 0 for n in NODES}
    return path,path_dict



    
def run_optimization_model(B,utilities):    

    model = pyo.ConcreteModel()

    #Sets---
    model.ARCS = pyo.Set(dimen=2,initialize=ARCS)

    model.NODES = pyo.Set(initialize=NODES)

    #Params---

    model.B = pyo.Param(mutable = True,initialize = B + 2)

    model.u = pyo.Param(model.NODES, initialize = utilities)

    model.N_s = pyo.Set(initialize=N_s)
    model.N_e = pyo.Set(initialize=N_e)

    #Vars---

    model.x = pyo.Var(model.ARCS, within=pyo.NonNegativeReals)
    model.y = pyo.Var(model.NODES, within=pyo.Binary)

    #Obj

    model.obj = pyo.Objective(expr = sum(model.u[n] * model.y[n] for n in model.NODES), sense='maximize')

    #Constraints

    def budget_limit_rule(model):
        return sum(model.x[i,j] for (i,j) in model.ARCS if i == 0) <= model.B

    model.BudgetLimit = pyo.Constraint(rule = budget_limit_rule)

   
    def flow_balance_rule(model,n):
        inflow = sum(model.x[i,j] for (i,j) in model.ARCS if j == n)
        outflow = sum(model.x[i,j] for (i,j) in model.ARCS if i == n)
        return inflow - outflow == model.y[n]

    model.FlowBalance = pyo.Constraint(model.NODES, rule = flow_balance_rule)

    def flow_if_selected_rule_capacity(model,i,j):
        return model.x[i,j] <= model.B * model.y[j]

    model.FlowIfSelected = pyo.Constraint(model.ARCS, rule = flow_if_selected_rule_capacity)

    def must_select_one_start(model):
        return sum(model.y[n] for n in model.N_s) == 1

    model.MustSelectOneStart= pyo.Constraint(rule = must_select_one_start)


    def must_select_one_end(model):
        return sum(model.y[n] for n in model.N_e) == 1

    model.MustSelectOneEnd= pyo.Constraint(rule = must_select_one_end)

    return model
    '''
    # Solve the model using GLPK
    solver = pyo.SolverFactory('glpk')
    results = solver.solve(model)
    
    # Print objective value
    #print("\nObjective Value:", pyo.value(model.obj))



    selected = {n: 0 for n in model.NODES}

    # Mark node j as selected if any y[n] == 1
    for n in model.NODES:
        if pyo.value(model.y[n]) > 0:
            selected[n] = 1
        if n in start + end:
            selected[n] = 1

    optimal_nodes = []

    for node, sel in selected.items():
        if sel == 1:
            optimal_nodes.append(node)

    '''
    

def bfs_shortest_path(ARCS, NODES,N_s,N_e,optimal_nodes):

    neighbors = {node: [] for node in optimal_nodes}
    
    for i, j in ARCS:
        if i in optimal_nodes and j in optimal_nodes:
            neighbors[i].append(j)
            
    visited = set()
    prev = {}
    queue = deque(N_s)
    visited.update(N_s)

    target = None
    while queue:
        current = queue.popleft()
        if current in N_e:
            target = current
            break
        for neighbor in neighbors.get(current,[]):
            if neighbor not in visited:
                visited.add(neighbor)
                prev[neighbor] = current
                queue.append(neighbor)

    # Step 4: Reconstruct path from city_a to city_b
    path = []
    if target:
        path = [target]
        while path[-1] not in N_s:
            path.append(prev[path[-1]])
    return len(path)-2

def generate_generous_budget_easy(k):
    return 2*(k-1)-1

def generate_generous_budget_medium(k):
    return 3*(k-1)-1

def model_with_updated_budget(utilities,start,end):
    start_time = time.time()
    initial_B = generate_generous_budget_medium(k)

    model = run_optimization_model(initial_B,utilities)

    solver = pyo.SolverFactory('gurobi')
    #solver._disable_solver_version_check = True
    results = solver.solve(model)

    optimal_nodes = [n for n in model.NODES if pyo.value(model.y[n]) > 0]

    new_B = bfs_shortest_path(ARCS, NODES,N_s,N_e,optimal_nodes)
    updated_B = new_B
    while len(optimal_nodes)-2 > new_B:
    
        model = run_optimization_model(new_B,utilities)
        #solver._disable_solver_version_check = True
        results = solver.solve(model)
        
        new_optimal_nodes = [n for n in model.NODES if pyo.value(model.y[n]) > 0]
        updated_B = bfs_shortest_path(ARCS, NODES,start,end,new_optimal_nodes)

        optimal_nodes = new_optimal_nodes
        new_B = updated_B
        
        

    selected = {n: 0 for n in model.NODES}

    for n in model.NODES:
        if pyo.value(model.y[n]) > 0:
            selected[n] = 1
        if n in start + end:
            selected[n] = 1

    end_time = time.time()
    time_taken = end_time - start_time
    
    return selected, time_taken,updated_B


def diff_opt_vs_greedy(selected_dict, greedy_dict, utilities, start, end):
    """
    selected_dict: {node: 0/1} from the optimizer
    greedy_dict:   {node: 0/1} from greedy
    utilities:     {node: utility}
    Returns a JSON-safe summary dict.
    """
    opt_nodes    = {n for n, v in selected_dict.items() if v == 1}
    greedy_nodes = {n for n, v in greedy_dict.items()   if v == 1}
    exclude = set(start+end)

    opt_core = opt_nodes - exclude
    greedy_core = greedy_nodes - exclude

    util_opt       = sum(utilities.get(n, 0) for n in opt_nodes)
    util_greedy    = sum(utilities.get(n, 0) for n in greedy_nodes)
    utility_gap    = util_opt - util_greedy  # >0 means optimal beat greedy

    # Intersection 
    both  = opt_core.intersection(greedy_core)

    # Union 
    union = opt_core.union(greedy_core)
    jaccard = jaccard = len(both) / len(union)
    difference = len(opt_core-greedy_core)

    return {
        "utils_for_opt_and_greedy": {
            "optimal": util_opt,
            "greedy": util_greedy,
            "utility_gap": utility_gap
        },
        "similarity": {
            "difference": difference,
            "jaccard": jaccard
        }
    }
'''

with open("3x3last_real_last_real_switch_cities_100_new_type_hubs.json", "r") as f:
    data = json.load(f)

total_time = 0

for name, entry in data.items():
    print(f"Running model for: {name}")

    k = entry["k"]
    utilities = {int(k): v for k, v in entry["utilities"].items()}
    initial_B = generate_generous_budget(k)

    # Run optimization
    selected, time_taken,updated_B = model_with_updated_budget(utilities, initial_B,start,end)
    path,path_dict = greedy_alg(ARCS,NODES,N_s,N_e,updated_B,utilities)
    # Store output and accumulate time
    data[name]["selected"] = selected
    data[name]["greedy_path"] = path_dict
    data[name]["optimal_utility"] = sum(utilities[n] for n in selected if selected[n] == 1)
    data[name]["greedy_utility"] = sum(utilities[n] for n in path_dict if path_dict[n] == 1)
    data[name]["updated_B"] = updated_B
    total_time += time_taken
    print(f"Time taken for {name} : {time_taken}")

print(f"\n All landscapes processed.")
print(f"Total time: {round(total_time, 2)} seconds")

#Save updated JSON
with open("3x3last_real_last_real_switch_cities_100_new_type_hubs.json", "w") as f:
    json.dump(data, f, indent=2)
'''
'''
# Load the data
with open("3x3tester.json", "r") as f:
    data = json.load(f)

# Just run for landscape_35
name = "landscape_35"
entry = data[name]
print(f"Running model for: {name}")

k = entry["k"]
utilities = {int(k): v for k, v in entry["utilities"].items()}
initial_B = generate_generous_budget(k)

# Run optimization
selected, time_taken, updated_B = model_with_updated_budget(utilities, start, end)

# Run greedy
path_1, path_dict_1 = greedy_alg(ARCS, NODES, N_s, N_e,start,end,updated_B,utilities)

opt_vs_g1 = diff_opt_vs_greedy(selected, path_dict_1, utilities)
# Store outputs
data[name]["B"] = updated_B
data[name]["selected"] = selected
data[name]["greedy_path1"] = path_dict_1

data[name]["diff_opt_vs_greedy1"] = opt_vs_g1

# Save just this update (optional)
with open("landscape_35_output.json", "w") as f:
    json.dump({name: data[name]}, f, indent=2)

print(f"Done. Time taken: {time_taken:.2f} seconds")
'''

with open("8x8_1_easy.json", "r") as f:
    data = json.load(f)

total_time = 0

for name, entry in data.items():
    print(f"Running model for: {name}")

    k = entry["k"]
    utilities = {int(k): v for k, v in entry["utilities"].items()}
    initial_B = generate_generous_budget_medium(k)

    # Run optimization
    selected, time_taken, updated_B = model_with_updated_budget(utilities, start, end)

    # Run greedy
    path_1, path_dict_1 = greedy_alg(ARCS, NODES, N_s, N_e,start,end,updated_B,utilities)

    opt_vs_g1 = diff_opt_vs_greedy(selected, path_dict_1, utilities)
    # Store outputs
    data[name]["B"] = updated_B
    data[name]["selected"] = selected
    data[name]["greedy_path1"] = path_dict_1

    data[name]["diff_opt_vs_greedy1"] = opt_vs_g1
    total_time += time_taken
    print(f"Time taken for {name} : {time_taken}")

print(f"\n All landscapes processed.")
print(f"Total time: {round(total_time, 2)} seconds")

#Save updated JSON
with open("8x8_medium_1.json", "w") as f:
    json.dump(data, f, indent=2)
    
    
