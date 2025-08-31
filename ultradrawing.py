import numpy as np
from hexalattice.hexalattice import create_hex_grid
import matplotlib.pyplot as plt
from matplotlib.patches import RegularPolygon
from math import sqrt
import random
import os
import json
from corridor_presets import corridor_8x8_3 as corridor
k = corridor["k"]

# === Cell and Board Classes ===
class Cell:
    def __init__(self, number, utility, cell_type="unknown"):
        self.number = number
        self.utility = utility
        self.cell_type = cell_type
        self.selected = False

    def __str__(self):
        return f"{self.number:3}" if self.selected else " 0 "

class Board:
    def __init__(self, rows, cols, utilities, types=None):
        self.rows = rows
        self.cols = cols
        self.board = []
        num = 1
        for r in range(rows):
            row = []
            for c in range(cols):
                utility = utilities.get(num, 0)
                cell_type = types.get(num, "unknown") if types else "unknown"
                row.append(Cell(num, utility, cell_type))
                num += 1
            self.board.append(row)

    def update_selection(self, selected_dict):
        for row in self.board:
            for cell in row:
                cell.selected = selected_dict.get(cell.number, 0) == 1

    def get_cells_flat(self):
        return [cell for row in self.board for cell in row]

    def to_array(self):
        return np.array(self.board)

    def from_array(self, arr):
        self.board = arr.tolist()

# === Draw Function ===
def draw_optimal_corridor(selected, utilities, types, filename=None, title="Optimal Corridor"):
    b = Board(rows=k, cols=k, utilities=utilities, types=types)
    b.update_selection(selected)

    original_array = b.to_array()
    rotated_array = np.rot90(original_array, k=2)
    b.from_array(rotated_array)
    cells = b.get_cells_flat()

    hex_centers, _ = create_hex_grid(nx=k, ny=k, min_diam=0.2, do_plot=False)
    fig, ax = plt.subplots(figsize=(6, 6), constrained_layout=True)
    radius = .2 / sqrt(3)

    for (x, y), cell in zip(reversed(hex_centers), cells):
        if cell.cell_type == "forest":
            facecolor = "darkgreen"
        elif cell.cell_type == "grassland":
            facecolor = "yellowgreen"
        elif cell.cell_type == "farmland":
            facecolor = "sandybrown"
        elif cell.cell_type == "city":
            facecolor = "gray"
        elif cell.cell_type == "habitat":
            facecolor = "lightgreen"
        elif cell.cell_type == "road":
            facecolor = "purple"
        else:
            facecolor = "white"

        hex_patch = RegularPolygon((x, y), numVertices=6, radius=radius, orientation=0,
                                   facecolor=facecolor, edgecolor="black", lw=1.0)
        ax.add_patch(hex_patch)
        ax.text(x, y, f"{cell.number}\n({cell.utility})", ha='center', va='center', fontsize=8)

    for (x, y), cell in zip(reversed(hex_centers), cells):
        if cell.selected:
            outline_patch = RegularPolygon((x, y), numVertices=6, radius=radius, orientation=0,
                                           facecolor='none', edgecolor='red', lw=2.0)
            ax.add_patch(outline_patch)

    ax.set_aspect('equal')
    ax.axis('off')
    buffer = 0.2
    x_coords = [x for x, y in hex_centers]
    y_coords = [y for x, y in hex_centers]
    ax.set_xlim(min(x_coords) - buffer, max(x_coords) + buffer)
    ax.set_ylim(min(y_coords) - buffer, max(y_coords) + buffer)

    plt.title(title, fontsize=14)

    if filename:
        plt.savefig(filename, dpi=300, format='pdf', bbox_inches='tight')
        plt.close(fig)
    else:
        plt.show()

# === Loop Over JSON Landscapes and Save ===
'''
os.makedirs("20_new_type_hubs_saved_landscapes", exist_ok=True)

with open("generated_landscapes.json") as f:
    data = json.load(f)

for name, landscape in data.items():
    types = {int(k): v for k, v in landscape["types"].items()}
    utilities = {int(k): v for k, v in landscape["utilities"].items()}
    filename = f"saved_landscapes/{name}.pdf"
    draw_optimal_corridor(selected, utilities, types, filename=filename, title=name)
'''

os.makedirs("8x8_medium_1", exist_ok=True)

with open("8x8_medium_1.json") as f:
    data = json.load(f)

for name, landscape in data.items():
    types = {int(k): v for k, v in landscape["types"].items()}
    utilities = {int(k): v for k, v in landscape["utilities"].items()}
    selected = {int(k): v for k, v in landscape["selected"].items()}
     # Create dummy utilities (e.g., all 0 or random)
    #utilities = {cell_id: 0 for cell_id in types.keys()}

    # No selection data, so mark none as selected
    #selected = {cell_id: 0 for cell_id in types.keys()}
    filename = f"8x8_medium_1/{name}.pdf"
    draw_optimal_corridor(selected, utilities, types, filename=filename, title=name)

'''
os.makedirs("land_35_test", exist_ok=True)

with open("landscape_35_output.json") as f:
    data = json.load(f)

# Only draw landscape 35
target = "landscape_35"   # or "landscape_35" depending on how it's stored in your JSON

if target in data:
    landscape = data[target]
    types = {int(k): v for k, v in landscape["types"].items()}
    utilities = {int(k): v for k, v in landscape["utilities"].items()}
    selected = {int(k): v for k, v in landscape.get("selected", {}).items()}

    filename = f"land_35_test/{target}.pdf"
    draw_optimal_corridor(selected, utilities, types, filename=filename, title=target)
else:
    print(f"Landscape {target} not found in JSON")
    '''
