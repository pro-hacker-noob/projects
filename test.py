import tkinter as tk
from tkinter import ttk, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import csv

# ===== CONFIG =====
COLORS = {'S': '#FF7F7F', 'A': '#FFBF7F', 'B': '#FFDF7F',
          'C': '#FFFF7F', 'D': '#BFFF7F', 'F': '#7FFF7F'}
RATINGS = ['S', 'A', 'B', 'C', 'D', 'F']

names = []
ratings = []

# ===== ROOT =====
root = tk.Tk()
root.withdraw()  # hide main root window

# ===== TK VARIABLES =====
BAR_WIDTH = tk.DoubleVar(master=root, value=0.6)
OUTLINE_WIDTH = tk.DoubleVar(master=root, value=1.2)
ZOOM = tk.DoubleVar(master=root, value=1.0)

# ===== GRAPH WINDOW =====
graph_win = tk.Toplevel(root)
graph_win.title("Graph")
graph_win.geometry("900x500")

fig, ax = plt.subplots(figsize=(8, 4))
canvas = FigureCanvasTkAgg(fig, master=graph_win)
canvas.get_tk_widget().pack(fill="both", expand=True)

# ===== SLIDERS =====
slider_frame = ttk.Frame(graph_win)
slider_frame.pack(fill="x", padx=5, pady=5)

def make_slider(label, var, frm, to):
    ttk.Label(slider_frame, text=label).pack(side='left', padx=5)
    ttk.Scale(slider_frame, from_=frm, to=to, variable=var,
              command=lambda e=None: update_chart(), orient='horizontal').pack(side='left')

make_slider("Bar Width", BAR_WIDTH, 0.2, 1.0)
make_slider("Outline Width", OUTLINE_WIDTH, 0.5, 3.0)
make_slider("Zoom", ZOOM, 0.5, 2.0)

# ===== DATA ENTRY WINDOW =====
data_win = tk.Toplevel(root)
data_win.title("Data Entry")
data_win.geometry("1200x600")

top_frame = ttk.Frame(data_win)
top_frame.pack(fill='x', padx=5, pady=5)

name_entry = ttk.Entry(top_frame, width=40)
name_entry.pack(side='left', padx=5)

def add_name():
    n = name_entry.get().strip()
    if n:
        names.append(n)
        ratings.append({r:0 for r in RATINGS})
        name_entry.delete(0, tk.END)
        rebuild_grid()
        update_chart()

ttk.Button(top_frame, text="Add Name", command=add_name).pack(side='left', padx=5)

def export_csv():
    path = filedialog.asksaveasfilename(defaultextension=".csv")
    if not path:
        return
    with open(path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Name'] + RATINGS)
        for n,r in zip(names, ratings):
            writer.writerow([n] + [r[k] for k in RATINGS])

ttk.Button(top_frame, text="Export CSV", command=export_csv).pack(side='left', padx=5)

# ===== SCROLLABLE GRID =====
canvas_grid = tk.Canvas(data_win)
canvas_grid.pack(fill='both', expand=True, side='left')

scroll_y = ttk.Scrollbar(data_win, orient='vertical', command=canvas_grid.yview)
scroll_y.pack(side='right', fill='y')
scroll_x = ttk.Scrollbar(data_win, orient='horizontal', command=canvas_grid.xview)
scroll_x.pack(side='bottom', fill='x')

canvas_grid.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
grid_frame = ttk.Frame(canvas_grid)
canvas_grid.create_window((0,0), window=grid_frame, anchor='nw')

def on_configure(event):
    canvas_grid.configure(scrollregion=canvas_grid.bbox("all"))
grid_frame.bind("<Configure>", on_configure)

value_labels = []

def change_rating(i,r,d):
    ratings[i][r] = max(0, ratings[i][r]+d)
    value_labels[i][r].config(text=str(ratings[i][r]))
    update_chart()

def rebuild_grid():
    for w in grid_frame.winfo_children():
        w.destroy()
    value_labels.clear()

    # Header row
    ttk.Label(grid_frame, text="Name", width=15, anchor='center').grid(row=0, column=0)
    for j,r in enumerate(RATINGS):
        ttk.Label(grid_frame, text=r, width=10, anchor='center').grid(row=0, column=1+j*3, columnspan=3)

    for i, n in enumerate(names):
        ttk.Label(grid_frame, text=n, width=15).grid(row=i+1, column=0, sticky='w')
        person_labels = {}
        for j,r in enumerate(RATINGS):
            ttk.Button(grid_frame, text="+", width=2, command=lambda i=i,r=r: change_rating(i,r,1)).grid(row=i+1, column=1+j*3)
            lbl = ttk.Label(grid_frame, text=str(ratings[i][r]), width=3, anchor='center')
            lbl.grid(row=i+1, column=2+j*3)
            ttk.Button(grid_frame, text="-", width=2, command=lambda i=i,r=r: change_rating(i,r,-1)).grid(row=i+1, column=3+j*3)
            person_labels[r] = lbl
        value_labels.append(person_labels)

# ===== CHART UPDATE =====
def update_chart():
    ax.clear()
    if not names:
        canvas.draw()
        return

    x = np.arange(len(names))
    perc = []
    for person in ratings:
        total = sum(person.values())
        perc.append([person[r]/total*100 if total>0 else 0 for r in RATINGS])
    perc = np.array(perc).T

    bottom = np.zeros(len(names))
    for i, r in enumerate(['F','D','C','B','A','S']):
        bars = ax.bar(x, perc[i], BAR_WIDTH.get(), bottom=bottom,
                      color=COLORS[r], edgecolor='black',
                      linewidth=OUTLINE_WIDTH.get(), label=r)
        for xi, yi, val in zip(x, bottom+perc[i]/2, perc[i]):
            if val > 0:
                ax.text(xi, yi, f"{val:.0f}%", ha='center', va='center', fontsize=8)
        bottom += perc[i]

    ax.set_ylim(0,100)
    ax.set_yticks(range(0,101,10))
    ax.set_ylabel("Percentage")
    ax.set_xticks(x)
    ax.set_xticklabels(names, rotation=45, ha='right')
    ax.set_title("Ratings (%)")
    ax.legend()
    fig.set_size_inches(8*ZOOM.get(), 4*ZOOM.get(), forward=True)
    canvas.draw()

update_chart()
root.mainloop()
