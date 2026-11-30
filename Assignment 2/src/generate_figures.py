"""
CS-5592: Design and Analysis of Algorithms - Assignment 2
Generate Problem 1 Graph Visualizations, Benchmarks, and Scaling Figures
Authors: Tina Nguyen (qpnh58@umsystem.edu) & Haoran (hzwkg@umsystem.edu)
Affiliation: University of Missouri - Kansas City (UMKC)
"""

import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from graph_labeling import (
    CrabGraph,
    ExactBacktrackingSolver,
    GeneralizedPetersenGraph,
    ScalableHeuristicSolver,
    ShipWheelGraph,
    benchmark_graph_labeling,
)

RESULTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "results"))
os.makedirs(RESULTS_DIR, exist_ok=True)


def plot_labeled_gp_graph(n: int, p: int, filename: str) -> None:
    """Draws a circular layout of GP(n, p) with vertex IDs, labels, and distinct edge weights."""
    gp = GeneralizedPetersenGraph(n, p)
    if n <= 16:
        res = ExactBacktrackingSolver(gp, timeout_per_k=10.0).find_minimum_k(max_k_offset=2)
    else:
        res = ScalableHeuristicSolver(gp).solve()

    if res.labels is None:
        res = ScalableHeuristicSolver(gp).solve()
    if res.labels is None:
        raise RuntimeError(f"Failed to obtain valid labeling for {gp.name}")

    labels = res.labels
    k = res.k

    G = nx.Graph()
    for i in range(2 * n):
        G.add_node(i)
    for u, v in gp.edges:
        G.add_edge(u, v, weight=labels[u] + labels[v])

    pos = {}
    r_out = 2.35
    r_in = 1.25
    for i in range(n):
        angle = 2 * math.pi * i / n + math.pi / 2
        pos[i] = (r_out * math.cos(angle), r_out * math.sin(angle))
        pos[n + i] = (r_in * math.cos(angle), r_in * math.sin(angle))

    fig, ax = plt.subplots(figsize=(10.5, 10.5))
    status_label = "Exact Optimal es(G)" if res.is_exact_minimal else "Feasible Labeling k"
    min_w, max_w = min(res.edge_weights), max(res.edge_weights)
    ax.set_title(
        f"Edge Irregular Vertex {k}-Labeling of GP({n}, {p})\n"
        f"|V|={gp.num_vertices}, |E|={gp.num_edges}, {status_label}={k} "
        f"(Lower Bound={gp.lower_bound_es()}, Weights: {min_w}..{max_w})",
        fontsize=12.5,
        fontweight="bold",
        pad=15,
    )

    node_colors = ["#4DA8DA" if i < n else "#F38181" for i in range(2 * n)]
    node_size = 950 if n <= 12 else 750
    nx.draw_networkx_nodes(
        G, pos, node_color=node_colors, node_size=node_size,
        edgecolors="#1B262C", linewidths=1.5, ax=ax,
    )

    node_labels = {
        i: f"u{i}\n({labels[i]})" if i < n else f"v{i - n}\n({labels[i]})"
        for i in range(2 * n)
    }
    nx.draw_networkx_labels(
        G, pos, labels=node_labels, font_size=8.5, font_weight="bold", font_color="#111111", ax=ax,
    )

    outer_edges = [(i, (i + 1) % n) for i in range(n)]
    spoke_edges = [(i, n + i) for i in range(n)]
    inner_edges = [(n + i, n + ((i + p) % n)) for i in range(n)]

    nx.draw_networkx_edges(G, pos, edgelist=outer_edges, edge_color="#2B580C", width=2.0, ax=ax, label="Outer Cycle")
    nx.draw_networkx_edges(G, pos, edgelist=spoke_edges, edge_color="#637373", width=1.8, style="dashed", ax=ax, label="Spokes")
    nx.draw_networkx_edges(G, pos, edgelist=inner_edges, edge_color="#D72323", width=1.9, ax=ax, label="Inner Star")

    outer_labels = {(u, v): str(G[u][v]["weight"]) for u, v in outer_edges}
    spoke_labels = {(u, v): str(G[u][v]["weight"]) for u, v in spoke_edges}
    inner_labels = {(u, v): str(G[u][v]["weight"]) for u, v in inner_edges}

    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=outer_labels, label_pos=0.5, font_size=8, font_color="#000080",
        bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9), ax=ax,
    )
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=spoke_labels, label_pos=0.5, font_size=8, font_color="#333333",
        bbox=dict(boxstyle="round,pad=0.12", fc="#F0F0F0", ec="none", alpha=0.9), ax=ax,
    )
    # Offset inner star labels toward endpoints to avoid central chord crowding.
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=inner_labels, label_pos=0.26, font_size=7.5, font_color="#8B0000",
        bbox=dict(boxstyle="round,pad=0.12", fc="#FFF0F0", ec="none", alpha=0.9), ax=ax,
    )

    ax.legend(loc="upper right", frameon=True, fontsize=10)
    ax.axis("off")
    plt.tight_layout()
    out_path = os.path.join(RESULTS_DIR, filename)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {out_path}")


def plot_ship_wheel_graph(filename: str = "ship_wheel_visualization.png") -> None:
    """Draws exact labeled Ship Wheel SW(8, 2) matching Assignment Slide 15."""
    sw = ShipWheelGraph(8, 2)
    res = ExactBacktrackingSolver(sw, timeout_per_k=10.0).find_minimum_k(max_k_offset=5)
    if res.labels is None or not res.is_valid:
        res = ScalableHeuristicSolver(sw).solve()
    if res.labels is None:
        raise RuntimeError("Failed to obtain valid labeling for ShipWheel(8, 2)")

    labels = res.labels
    k = res.k

    G = nx.Graph()
    for i in range(sw.num_vertices):
        G.add_node(i)
    for u, v in sw.edges:
        G.add_edge(u, v, weight=labels[u] + labels[v])

    pos = {0: (0.0, 0.0)}
    r_rim = 1.9
    r_leaf = 3.05
    leaf_idx = 9
    for i in range(1, 9):
        angle = 2 * math.pi * (i - 1) / 8 + math.pi / 2
        pos[i] = (r_rim * math.cos(angle), r_rim * math.sin(angle))
        pos[leaf_idx] = (r_leaf * math.cos(angle - 0.16), r_leaf * math.sin(angle - 0.16))
        pos[leaf_idx + 1] = (r_leaf * math.cos(angle + 0.16), r_leaf * math.sin(angle + 0.16))
        leaf_idx += 2

    fig, ax = plt.subplots(figsize=(10, 10))
    min_w, max_w = min(res.edge_weights), max(res.edge_weights)
    ax.set_title(
        f"Vertex k-Labeling of Ship Wheel Graph SW(8, 2)\n"
        f"|V|={sw.num_vertices}, |E|={sw.num_edges}, " + r"$\Delta$=" + f"{sw.max_degree}, k={k} "
        f"(Lower Bound={sw.lower_bound_es()}, Weights: {min_w}..{max_w})",
        fontsize=12.5,
        fontweight="bold",
        pad=15,
    )

    colors = ["#FFD460"] + ["#00ADB5"] * 8 + ["#EA5455"] * 16
    nx.draw_networkx_nodes(
        G, pos, node_color=colors, node_size=650, edgecolors="#222831", linewidths=1.5, ax=ax,
    )
    node_labels = {i: f"{i}\n({labels[i]})" for i in range(sw.num_vertices)}
    nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=8, font_weight="bold", ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color="#393E46", width=1.5, alpha=0.8, ax=ax)

    edge_labels = {(u, v): str(d["weight"]) for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, font_size=7.2, font_color="#1B262C",
        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.85), ax=ax,
    )

    ax.axis("off")
    plt.tight_layout()
    out_path = os.path.join(RESULTS_DIR, filename)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {out_path}")


def plot_crab_graph(filename: str = "crab_visualization.png") -> None:
    """Draws exact labeled Crab Graph Crab(8, 2) = C_8 o K_2_bar in a circular ring layout."""
    crab = CrabGraph(8, 2)
    res = ExactBacktrackingSolver(crab, timeout_per_k=10.0).find_minimum_k(max_k_offset=5)
    if res.labels is None or not res.is_valid:
        res = ScalableHeuristicSolver(crab).solve()
    if res.labels is None:
        raise RuntimeError("Failed to obtain valid labeling for Crab(8, 2)")

    labels = res.labels
    k = res.k

    G = nx.Graph()
    for i in range(crab.num_vertices):
        G.add_node(i)
    for u, v in crab.edges:
        G.add_edge(u, v, weight=labels[u] + labels[v])

    pos = {}
    r_ring = 1.9
    r_leaf = 3.05
    for i in range(8):
        angle = 2 * math.pi * i / 8 + math.pi / 2
        pos[i] = (r_ring * math.cos(angle), r_ring * math.sin(angle))
        leaf0 = 8 + 2 * i
        pos[leaf0] = (r_leaf * math.cos(angle - 0.16), r_leaf * math.sin(angle - 0.16))
        pos[leaf0 + 1] = (r_leaf * math.cos(angle + 0.16), r_leaf * math.sin(angle + 0.16))

    fig, ax = plt.subplots(figsize=(10, 10))
    min_w, max_w = min(res.edge_weights), max(res.edge_weights)
    ax.set_title(
        r"Vertex $k$-Labeling of Crab Graph $\mathrm{Crab}(8, 2)$ (Corona Ring $C_8 \odot \overline{K_2}$)" + "\n" +
        f"|V|={crab.num_vertices}, |E|={crab.num_edges}, " + r"$\Delta$=" + f"{crab.max_degree}, k={k} "
        f"(Lower Bound={crab.lower_bound_es()}, Weights: {min_w}..{max_w})",
        fontsize=12.5,
        fontweight="bold",
        pad=15,
    )

    colors = ["#00ADB5"] * 8 + ["#EA5455"] * 16
    nx.draw_networkx_nodes(
        G, pos, node_color=colors, node_size=650, edgecolors="#222831", linewidths=1.5, ax=ax,
    )
    node_labels = {i: f"{i}\n({labels[i]})" for i in range(crab.num_vertices)}
    nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=8, font_weight="bold", ax=ax)
    nx.draw_networkx_edges(G, pos, edge_color="#393E46", width=1.6, alpha=0.85, ax=ax)

    edge_labels = {(u, v): str(d["weight"]) for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(
        G, pos, edge_labels=edge_labels, font_size=7.5, font_color="#1B262C",
        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.88), ax=ax,
    )

    ax.axis("off")
    plt.tight_layout()
    out_path = os.path.join(RESULTS_DIR, filename)
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved: {out_path}")


def generate_graph_benchmark_plots_and_csv() -> None:
    """Benchmarks GP(n, p) and saves results/graph_benchmarks.csv and scaling plots."""
    records = benchmark_graph_labeling()
    df = pd.DataFrame(records)
    csv_path = os.path.join(RESULTS_DIR, "graph_benchmarks.csv")
    df.to_csv(csv_path, index=False)
    print(f"Saved: {csv_path}")

    orders = df["Order_V"].values
    heur_times = df["Heuristic_Time_s"].values
    heur_mems = df["Heuristic_Memory_KB"].values

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    ax1.plot(
        orders, heur_times, "o-", color="#1F77B4", linewidth=2, markersize=6,
        label=r"Greedy Constructive T(s) ($O(n^2)$)",
    )
    opt_mask = (df["Exact_Status"] == "OPTIMAL") & (df["Exact_Time_s"] != "-")
    if opt_mask.any():
        ax1.plot(
            df.loc[opt_mask, "Order_V"],
            df.loc[opt_mask, "Exact_Time_s"].astype(float),
            "s--", color="#D62728", linewidth=2, markersize=6,
            label="Exact Backtracking OPTIMAL T(s)",
        )
    feas_mask = (df["Exact_Status"] == "FEASIBLE") & (df["Exact_Time_s"] != "-")
    if feas_mask.any():
        ax1.plot(
            df.loc[feas_mask, "Order_V"],
            df.loc[feas_mask, "Exact_Time_s"].astype(float),
            "D", color="#FF7F0E", markersize=7,
            label="Exact Backtracking FEASIBLE T(s)",
        )

    ax1.set_xlabel("Order |V| = 2n", fontsize=12, fontweight="bold")
    ax1.set_ylabel("Execution Time (seconds)", fontsize=12, fontweight="bold")
    ax1.set_title("Observed Runtime vs Graph Order (Greedy: O(n^2))", fontsize=12, fontweight="bold")
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.grid(True, which="both", ls="--", alpha=0.6)
    ax1.legend(fontsize=9.5)

    ax2.plot(
        orders, heur_mems, "^-", color="#2CA02C", linewidth=2, markersize=6,
        label="Total Peak Memory: Graph + Solver (KB)",
    )
    ax2.set_xlabel("Order |V| = 2n", fontsize=12, fontweight="bold")
    ax2.set_ylabel("Total Peak Memory: Graph + Solver (KB)", fontsize=11.5, fontweight="bold")
    ax2.set_title("Total Peak Memory: Graph + Solver (KB)", fontsize=12, fontweight="bold")
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.grid(True, which="both", ls="--", alpha=0.6)
    ax2.legend(fontsize=9.5)

    plt.tight_layout()
    out_plot1 = os.path.join(RESULTS_DIR, "graph_scaling_time_memory.png")
    plt.savefig(out_plot1, dpi=300)
    plt.close()
    print(f"Saved: {out_plot1}")

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(
        orders, df["Lower_Bound"], "g^-", linewidth=2.5, markersize=7,
        label=r"Theoretical Lower Bound: $\max(\lceil(|E|+1)/2\rceil, \Delta)$",
    )
    ax.plot(
        orders, df["Heuristic_k"], "bo--", linewidth=2.0, markersize=6,
        label=r"Greedy Heuristic Result $k$",
    )

    if opt_mask.any():
        ax.plot(
            df.loc[opt_mask, "Order_V"], df.loc[opt_mask, "Exact_k"].astype(int),
            "r*", markersize=10, label=r"Exact Proven $es(G)$ (Backtracking)",
        )
    if feas_mask.any():
        feas_k = [int(str(v).split()[0]) for v in df.loc[feas_mask, "Exact_k"]]
        ax.plot(
            df.loc[feas_mask, "Order_V"], feas_k,
            "s", color="#FF7F0E", markersize=7, label="Exact Solver Feasible Upper Bound",
        )

    ax.plot(
        orders, df["Asim_Complete_Ref_Log"], "m:", linewidth=2.0,
        label=r"Complete-Graph Reference: $|E|\log_2 |V|$ (Asim et al., 2018)",
    )

    ax.set_xlabel("Order |V| = 2n", fontsize=12, fontweight="bold")
    ax.set_ylabel("Label Value k", fontsize=12, fontweight="bold")
    ax.set_title(r"Vertex $k$-Labeling: Algorithmic Results vs Theoretical Bounds", fontsize=13, fontweight="bold")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.grid(True, which="both", ls="--", alpha=0.6)
    ax.legend(fontsize=10)

    plt.tight_layout()
    out_plot2 = os.path.join(RESULTS_DIR, "graph_bounds_comparison.png")
    plt.savefig(out_plot2, dpi=300)
    plt.close()
    print(f"Saved: {out_plot2}")


if __name__ == "__main__":
    print("Generating Problem 1 Graph Visualizations...")
    plot_labeled_gp_graph(5, 2, "gp5_2_labeling_visualization.png")
    plot_labeled_gp_graph(12, 5, "gp12_5_labeling_visualization.png")
    plot_ship_wheel_graph("ship_wheel_visualization.png")
    plot_crab_graph("crab_visualization.png")

    print("\nGenerating Problem 1 Graph Benchmarks and Scaling Plots...")
    generate_graph_benchmark_plots_and_csv()

    print("\nAll Problem 1 figures and benchmark CSV generated successfully!")
