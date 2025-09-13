# src/processing/heatmap.py
import numpy as np, matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter
import csv, os

def make_heatmap_from_positions(positions_csv, out_path="reports/heatmap.png", bins=(120,120)):
    xs, ys = [], []
    try:
        with open(positions_csv, newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for r in reader:
                try:
                    xs.append(float(r['x']))
                    ys.append(float(r['y']))
                except:
                    continue
    except FileNotFoundError:
        xs = []
        ys = []

    if not xs:
        plt.figure(figsize=(4,3))
        plt.text(0.5, 0.5, "No position data", ha='center', va='center')
        plt.axis('off')
        os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
        plt.savefig(out_path, bbox_inches='tight', pad_inches=0)
        plt.close()
        return out_path

    H, xedges, yedges = np.histogram2d(xs, ys, bins=bins)
    Hs = gaussian_filter(H, sigma=3)
    plt.figure(figsize=(5,4))
    plt.imshow(Hs.T, origin='lower', aspect='auto')
    plt.axis('off')
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    plt.savefig(out_path, bbox_inches='tight', pad_inches=0)
    plt.close()
    return out_path
