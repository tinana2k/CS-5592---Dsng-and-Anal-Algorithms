"""
CS-5592: Design and Analysis of Algorithms - Assignment 2
Problem 1: Vertex k-Labeling of Graphs Using Algorithmic Approach
Authors: Tina Nguyen (qpnh58@umsystem.edu) & Haoran (hzwkg@umsystem.edu)
Affiliation: University of Missouri - Kansas City (UMKC)

Implements adjacency-list graph structures with 2-hop conflict sets,
exact constraint backtracking, greedy constructive labeling, and
theoretical bounding models for edge irregular k-labeling on:
1. Generalized Petersen Graphs GP(n, p)
2. Ship Wheel Graphs SW(n, m)
3. Crab Graphs Crab(n, m) = C_n o K_m_bar (corona ring topology)
"""

import math
import random
import time
import tracemalloc
from typing import Any, Callable, Dict, List, Optional, Set, Tuple


class SearchStatus:
    FOUND = "FOUND"
    PROVEN_UNSAT = "PROVEN_UNSAT"
    TIMEOUT = "TIMEOUT"


class Graph:
    """Undirected simple graph stored as an adjacency list with 2-hop conflict sets."""

    def __init__(self, name: str, num_vertices: int, edges: List[Tuple[int, int]]):
        if num_vertices <= 0:
            raise ValueError(f"num_vertices must be positive, got {num_vertices}")
        self.name = name
        self.num_vertices = num_vertices

        validated_edges: List[Tuple[int, int]] = []
        seen: Set[Tuple[int, int]] = set()
        for idx, (u, v) in enumerate(edges):
            if not (0 <= u < num_vertices and 0 <= v < num_vertices):
                raise ValueError(
                    f"Edge {idx} ({u}, {v}) has vertex index out of bounds [0, {num_vertices - 1}]"
                )
            if u == v:
                raise ValueError(f"Self-loop detected at vertex {u}. Simple graphs only.")
            edge_norm = (min(u, v), max(u, v))
            if edge_norm in seen:
                raise ValueError(f"Duplicate edge detected: ({u}, {v}). Simple graphs only.")
            seen.add(edge_norm)
            validated_edges.append(edge_norm)

        self.edges = sorted(validated_edges)
        self.num_edges = len(self.edges)

        self.adj: List[List[Tuple[int, int]]] = [[] for _ in range(num_vertices)]
        self.degree: List[int] = [0] * num_vertices
        for e_idx, (u, v) in enumerate(self.edges):
            self.adj[u].append((v, e_idx))
            self.adj[v].append((u, e_idx))
            self.degree[u] += 1
            self.degree[v] += 1

        self.max_degree = max(self.degree) if self.degree else 0
        self.min_degree = min(self.degree) if self.degree else 0

        # Two vertices sharing a common neighbor cannot share a label because their
        # incident edges to that neighbor would produce identical weights.
        self.two_hop: List[Set[int]] = [set() for _ in range(num_vertices)]
        for v in range(num_vertices):
            for nbr, _ in self.adj[v]:
                for nbr2, _ in self.adj[nbr]:
                    if nbr2 != v:
                        self.two_hop[v].add(nbr2)

    def lower_bound_es(self) -> int:
        """
        Theorem 1 (Ahmad, Al-Mushayt, Bača, 2014):
        es(G) >= max(ceil((|E(G)| + 1) / 2), Delta(G)).
        """
        formula_bound = math.ceil((self.num_edges + 1) / 2)
        return max(formula_bound, self.max_degree)

    def upper_bound_fibonacci(self) -> int:
        """
        Theorem 2 (Ahmad et al., 2014):
        es(G) <= F_{|V|} where F_1 = 1, F_2 = 2, F_n = F_{n-1} + F_{n-2}.
        """
        if self.num_vertices <= 1:
            return 1
        a, b = 1, 2
        for _ in range(3, self.num_vertices + 1):
            a, b = b, a + b
        return b

    def reference_bound_asim_log(self) -> float:
        """
        Complete-graph reference curve |E| * log2(|V|) (Asim et al., 2018).
        Used as a logarithmic comparison curve rather than a tight GP(n, p) bound.
        """
        if self.num_vertices <= 1:
            return float(self.num_edges)
        return self.num_edges * math.log2(self.num_vertices)


class GeneralizedPetersenGraph(Graph):
    """
    Generalized Petersen Graph GP(n, p).
    Order: 2n (outer cycle u_0..u_{n-1}, inner star v_0..v_{n-1}).
    Size: 3n (n outer edges, n spokes, n inner edges), 3-regular (Delta = 3).
    Requires n >= 3 and 1 <= p < n / 2 so inner chords remain simple.
    """

    def __init__(self, n: int, p: int):
        if n < 3:
            raise ValueError(f"n must be >= 3, got n={n}")
        if not (1 <= p < n / 2):
            raise ValueError(
                f"For a simple 3-regular GP(n, p), parameter p must satisfy 1 <= p < n/2 "
                f"(got n={n}, p={p})"
            )

        edges: List[Tuple[int, int]] = []
        for i in range(n):
            edges.append((i, (i + 1) % n))
        for i in range(n):
            edges.append((i, n + i))
        for i in range(n):
            edges.append((n + i, n + ((i + p) % n)))

        super().__init__(f"GP({n}, {p})", 2 * n, edges)
        self.n = n
        self.p = p

        assert self.num_vertices == 2 * n, f"Expected 2n={2 * n} vertices, got {self.num_vertices}"
        assert self.num_edges == 3 * n, f"Expected 3n={3 * n} edges, got {self.num_edges}"
        assert all(d == 3 for d in self.degree), f"All vertices must have degree 3, got {self.degree}"

    def get_canonical_traversal_order(self) -> List[int]:
        """
        Sequential Cycle Order: [u_0..u_{n-1}, v_0..v_{n-1}].
        Completes the outer cycle first so every subsequent inner vertex v_i immediately
        anchors its spoke (u_i, v_i) and triggers tighter 2-hop pruning.
        """
        return list(range(2 * self.n))

    def get_coupled_spoke_order(self) -> List[int]:
        """
        Coupled Spoke Order: [u_0, v_0, u_1, v_1, ..., u_{n-1}, v_{n-1}].
        Provided for controlled traversal-order ablation experiments.
        """
        order: List[int] = []
        for i in range(self.n):
            order.append(i)
            order.append(self.n + i)
        return order


class ShipWheelGraph(Graph):
    """
    Ship Wheel Graph SW(n, m).
    Hub vertex 0, rim cycle vertices 1..n, and m pendant leaves per rim vertex (n+1..).
    Order: 1 + n + n * m, Size: 2n + n * m.
    Uses default degree-descending solver order (no canonical override).
    """

    def __init__(self, n: int, m: int = 2):
        if n < 3:
            raise ValueError(f"Rim size n must be >= 3, got n={n}")
        if m < 1:
            raise ValueError(f"Leaves per rim vertex m must be >= 1, got m={m}")

        edges: List[Tuple[int, int]] = []
        for i in range(1, n + 1):
            edges.append((0, i))
        for i in range(1, n + 1):
            nxt = 1 if i == n else i + 1
            edges.append((i, nxt))
        leaf_idx = n + 1
        for i in range(1, n + 1):
            for _ in range(m):
                edges.append((i, leaf_idx))
                leaf_idx += 1

        super().__init__(f"ShipWheel({n}, {m})", 1 + n + n * m, edges)
        self.rim_size = n
        self.leaves_per_rim = m


class CrabGraph(Graph):
    """
    Crab Graph Crab(n, m) = C_n o K_m_bar (corona ring topology).
    Central ring vertices 0..n-1 connected by cycle edges (i, (i + 1) % n),
    with m pendant leaves attached to each ring vertex i at indices n + i*m .. n + (i+1)*m - 1.
    Order: n + n * m, Size: n + n * m, max_degree: m + 2 (for n >= 3).
    """

    def __init__(self, n: int, m: int = 2):
        if n < 3:
            raise ValueError(f"Ring size n must be >= 3, got n={n}")
        if m < 1:
            raise ValueError(f"Leaves per ring vertex m must be >= 1, got m={m}")

        edges: List[Tuple[int, int]] = []
        for i in range(n):
            edges.append((i, (i + 1) % n))
        for i in range(n):
            base_leaf = n + i * m
            for j in range(m):
                edges.append((i, base_leaf + j))

        super().__init__(f"Crab({n}, {m})", n + n * m, edges)
        self.ring_size = n
        self.leaves_per_ring = m

    def get_canonical_traversal_order(self) -> List[int]:
        """
        Interleaves each ring vertex with its m pendant leaves so leaf weights
        constrain the local neighborhood immediately after each ring node is assigned.
        """
        order: List[int] = []
        for i in range(self.ring_size):
            order.append(i)
            base_leaf = self.ring_size + i * self.leaves_per_ring
            for j in range(self.leaves_per_ring):
                order.append(base_leaf + j)
        return order


class LabelingResult:
    """Encapsulates vertex k-labeling output, validation, and performance metrics."""

    def __init__(
        self,
        graph: Graph,
        algorithm_name: str,
        labels: Optional[List[int]],
        k: int,
        runtime_sec: float,
        memory_bytes: int,
        search_status: str = SearchStatus.FOUND,
        is_exact_minimal: bool = False,
        nodes_explored: int = 0,
    ):
        self.graph = graph
        self.algorithm_name = algorithm_name
        self.labels = labels
        self.k = k
        self.runtime_sec = runtime_sec
        self.memory_bytes = memory_bytes
        self.search_status = search_status
        self.is_exact_minimal = is_exact_minimal
        self.nodes_explored = nodes_explored
        self.is_valid = False
        self.edge_weights: List[int] = []
        self.unique_weights_count = 0

        if labels is not None:
            if len(labels) != graph.num_vertices:
                raise ValueError(
                    f"Label count {len(labels)} does not match graph vertices {graph.num_vertices}"
                )
            self._validate()

    def _validate(self) -> None:
        assert self.labels is not None
        self.edge_weights = [self.labels[u] + self.labels[v] for u, v in self.graph.edges]
        unique_set = set(self.edge_weights)
        self.unique_weights_count = len(unique_set)
        weights_distinct = len(unique_set) == self.graph.num_edges
        labels_positive = all(1 <= val <= self.k for val in self.labels)
        self.is_valid = weights_distinct and labels_positive


def measure_peak_memory(
    graph_factory: Callable[[], Graph],
    solver_fn: Callable[[Graph], Any],
) -> int:
    """
    Measures combined peak Python heap memory (bytes) across both graph construction
    and solver execution. Run separately from timed passes because tracemalloc adds
    heavy per-frame instrumentation overhead to Python recursion.
    """
    if tracemalloc.is_tracing():
        tracemalloc.stop()
    tracemalloc.start()
    try:
        graph = graph_factory()
        solver_fn(graph)
        _, peak = tracemalloc.get_traced_memory()
        return peak
    finally:
        tracemalloc.stop()


class ExactBacktrackingSolver:
    """
    Algorithm 1: Depth-First Constraint Backtracking with Early Collision Pruning.
    Uses structural vertex ordering and 2-hop neighborhood conflict pruning.
    Returns explicit status: FOUND, PROVEN_UNSAT, or TIMEOUT.
    """

    def __init__(self, graph: Graph, timeout_per_k: float = 10.0):
        self.graph = graph
        self.timeout_per_k = timeout_per_k

    def solve_for_k(
        self,
        k: int,
        custom_order: Optional[List[int]] = None,
    ) -> Tuple[str, Optional[List[int]], int]:
        """Solves for a fixed k, returning (status, labels, nodes_explored)."""
        start_time = time.perf_counter()
        num_v = self.graph.num_vertices
        labels = [-1] * num_v
        used_weights: Set[int] = set()
        nodes_count = 0
        timed_out = False

        if custom_order is not None:
            order = custom_order
        elif hasattr(self.graph, "get_canonical_traversal_order"):
            order = self.graph.get_canonical_traversal_order()
        else:
            order = sorted(range(num_v), key=lambda x: self.graph.degree[x], reverse=True)

        def backtrack(step: int) -> Optional[List[int]]:
            nonlocal nodes_count, timed_out
            if time.perf_counter() - start_time > self.timeout_per_k:
                timed_out = True
                return None
            if step == num_v:
                return list(labels)

            v = order[step]
            labeled_nbrs = [nbr for nbr, _ in self.graph.adj[v] if labels[nbr] != -1]
            forbidden_labels = {
                labels[nbr2] for nbr2 in self.graph.two_hop[v] if labels[nbr2] != -1
            }

            for val in range(1, k + 1):
                if timed_out:
                    return None
                if val in forbidden_labels:
                    continue

                conflict = False
                new_weights: List[int] = []
                for nbr in labeled_nbrs:
                    w = val + labels[nbr]
                    if w in used_weights or w in new_weights:
                        conflict = True
                        break
                    new_weights.append(w)

                if not conflict:
                    nodes_count += 1
                    labels[v] = val
                    for w in new_weights:
                        used_weights.add(w)

                    res = backtrack(step + 1)
                    if res is not None:
                        return res

                    labels[v] = -1
                    for w in new_weights:
                        used_weights.remove(w)

            return None

        sol = backtrack(0)
        if sol is not None:
            return SearchStatus.FOUND, sol, nodes_count
        if timed_out:
            return SearchStatus.TIMEOUT, None, nodes_count
        return SearchStatus.PROVEN_UNSAT, None, nodes_count

    def find_minimum_k(self, max_k_offset: int = 10) -> LabelingResult:
        """
        Tests candidate k starting from lower_bound_es() upwards.
        Marks is_exact_minimal = True only when k == lower_bound or every smaller k
        in [LB, k - 1] was exhaustively PROVEN_UNSAT.
        """
        start_time = time.perf_counter()
        lb = self.graph.lower_bound_es()

        best_sol: Optional[List[int]] = None
        best_k = -1
        proven_unsat_below = True
        overall_status = SearchStatus.TIMEOUT
        total_nodes = 0

        for k in range(lb, lb + max_k_offset + 1):
            status, sol, nodes = self.solve_for_k(k)
            total_nodes += nodes
            if status == SearchStatus.FOUND:
                best_sol = sol
                best_k = k
                overall_status = SearchStatus.FOUND
                break
            if status == SearchStatus.TIMEOUT:
                proven_unsat_below = False

        dur = time.perf_counter() - start_time
        is_minimal = (best_sol is not None) and (best_k == lb or proven_unsat_below)

        return LabelingResult(
            self.graph,
            "Exact Backtracking",
            best_sol,
            best_k,
            dur,
            0,
            search_status=overall_status,
            is_exact_minimal=is_minimal,
            nodes_explored=total_nodes,
        )


class ScalableHeuristicSolver:
    """
    Algorithm 2: Deterministic Greedy Constructive Labeling with 2-Hop Conflict Avoidance.
    Visits vertices in canonical structural order and assigns the smallest positive label
    satisfying:
    (1) val != label of any 2-hop neighbor (prevents incident edge collisions)
    (2) val + label(nbr) != any previously assigned edge weight.

    Time Complexity: O(|V| * K * Delta + |V| * Delta^2) = Theta(n^2) on GP(n, p),
    where Delta = 3 and the candidate search range K grows as Theta(n).
    Space Complexity: O(|V| + |E|) = O(n).
    """

    def __init__(self, graph: Graph):
        self.graph = graph

    def solve(self, seed: Optional[int] = None) -> LabelingResult:
        start_time = time.perf_counter()
        num_v = self.graph.num_vertices

        if hasattr(self.graph, "get_canonical_traversal_order"):
            order = list(self.graph.get_canonical_traversal_order())
        else:
            order = sorted(range(num_v), key=lambda x: self.graph.degree[x], reverse=True)

        if seed is not None:
            random.Random(seed).shuffle(order)

        labels = [-1] * num_v
        used_weights: Set[int] = set()
        current_max = 1

        for v in order:
            labeled_nbrs = [nbr for nbr, _ in self.graph.adj[v] if labels[nbr] != -1]
            forbidden_labels = {
                labels[nbr2] for nbr2 in self.graph.two_hop[v] if labels[nbr2] != -1
            }

            val = 1
            while True:
                if val in forbidden_labels:
                    val += 1
                    continue

                conflict = False
                new_w: List[int] = []
                for nbr in labeled_nbrs:
                    w = val + labels[nbr]
                    if w in used_weights or w in new_w:
                        conflict = True
                        break
                    new_w.append(w)

                if not conflict:
                    labels[v] = val
                    for w in new_w:
                        used_weights.add(w)
                    if val > current_max:
                        current_max = val
                    break
                val += 1

        dur = time.perf_counter() - start_time

        return LabelingResult(
            self.graph,
            "Greedy Constructive",
            labels,
            current_max,
            dur,
            0,
            search_status=SearchStatus.FOUND,
            is_exact_minimal=False,
        )


def export_labeling_details(res: LabelingResult) -> Dict[str, Any]:
    """Exports full vertex label assignments and all induced edge weights."""
    if res.labels is None:
        return {"error": "No valid labeling exists for this result"}

    is_gp = isinstance(res.graph, GeneralizedPetersenGraph)
    edge_weights: List[Dict[str, Any]] = []
    for u, v in res.graph.edges:
        entry: Dict[str, Any] = {
            "edge": (u, v),
            "phi_u": res.labels[u],
            "phi_v": res.labels[v],
            "weight": res.labels[u] + res.labels[v],
        }
        if is_gp:
            n = res.graph.n
            if u < n and v < n:
                entry["edge_type"] = "outer"
            elif u >= n and v >= n:
                entry["edge_type"] = "inner"
            else:
                entry["edge_type"] = "spoke"
        edge_weights.append(entry)

    return {
        "graph_name": res.graph.name,
        "order_V": res.graph.num_vertices,
        "size_E": res.graph.num_edges,
        "lower_bound": res.graph.lower_bound_es(),
        "achieved_k": res.k,
        "is_valid": res.is_valid,
        "is_exact_minimal": res.is_exact_minimal,
        "runtime_s": res.runtime_sec,
        "peak_mem_kb": res.memory_bytes / 1024,
        "vertex_labels": {v: res.labels[v] for v in range(res.graph.num_vertices)},
        "edge_weights": edge_weights,
        "distinct_weights_sequence": sorted(res.edge_weights),
        "unique_weights_count": res.unique_weights_count,
    }


def compare_traversal_orders(
    gp: GeneralizedPetersenGraph,
    k: int,
    timeout_sec: float = 5.0,
) -> Dict[str, Any]:
    """
    Compares Sequential Cycle Order against Coupled Spoke Order on GP(n, p)
    using pure perf_counter timing without tracemalloc overhead.
    """
    seq_order = gp.get_canonical_traversal_order()
    coupled_order = gp.get_coupled_spoke_order()
    solver = ExactBacktrackingSolver(gp, timeout_per_k=timeout_sec)

    t0 = time.perf_counter()
    s_status, _, s_nodes = solver.solve_for_k(k, custom_order=seq_order)
    s_time = time.perf_counter() - t0

    t1 = time.perf_counter()
    c_status, _, c_nodes = solver.solve_for_k(k, custom_order=coupled_order)
    c_time = time.perf_counter() - t1

    return {
        "graph": gp.name,
        "k": k,
        "sequential": {
            "status": s_status,
            "nodes_explored": s_nodes,
            "time_s": s_time,
            "success": s_status == SearchStatus.FOUND,
        },
        "coupled_spoke": {
            "status": c_status,
            "nodes_explored": c_nodes,
            "time_s": c_time,
            "success": c_status == SearchStatus.FOUND,
        },
        "node_reduction_factor": (c_nodes / s_nodes) if s_nodes > 0 else float("inf"),
    }


def benchmark_graph_labeling() -> List[Dict[str, Any]]:
    """
    Benchmarks Exact Backtracking (n <= 16) and Scalable Greedy Constructive labeling
    across 18 verified GP(n, p) instances (1 <= p < n / 2).
    Heuristic_Memory_KB measures combined Graph + Solver peak Python heap allocation
    via a separate tracemalloc pass so timed runs remain unperturbed.
    """
    test_suite = [
        (3, 1), (4, 1), (5, 2), (6, 2), (7, 2), (8, 3), (9, 2), (10, 3), (12, 5), (16, 5),
        (20, 7), (25, 7), (30, 9), (50, 11), (100, 21), (200, 31), (500, 41), (1000, 51),
    ]

    results: List[Dict[str, Any]] = []
    print("=" * 98)
    print(
        f"{'Graph':<12} | {'|V|':<5} | {'|E|':<5} | {'LB':<5} | {'Exact es':<9} | "
        f"{'Exact Status':<12} | {'Heur k':<8} | {'Exact T(s)':<10} | {'Heur T(s)':<9} | {'Valid'}"
    )
    print("-" * 98)

    for n, p in test_suite:
        gp = GeneralizedPetersenGraph(n, p)
        lb = gp.lower_bound_es()

        exact_k = "-"
        exact_status = "-"
        exact_time: Any = "-"
        exact_time_disp = "-"
        if n <= 16:
            exact_solver = ExactBacktrackingSolver(gp, timeout_per_k=2.0)
            exact_res = exact_solver.find_minimum_k(max_k_offset=2)
            if exact_res.is_valid and exact_res.is_exact_minimal:
                exact_k = str(exact_res.k)
                exact_status = "OPTIMAL"
                exact_time = exact_res.runtime_sec
                exact_time_disp = f"{exact_res.runtime_sec:.5f}"
            elif exact_res.is_valid:
                exact_k = f"{exact_res.k} (ub)"
                exact_status = "FEASIBLE"
                exact_time = exact_res.runtime_sec
                exact_time_disp = f"{exact_res.runtime_sec:.5f}"
            else:
                exact_status = "TIMEOUT"

        heur_res = ScalableHeuristicSolver(gp).solve()
        total_peak_bytes = measure_peak_memory(
            lambda n=n, p=p: GeneralizedPetersenGraph(n, p),
            lambda g: ScalableHeuristicSolver(g).solve(),
        )
        heur_res.memory_bytes = total_peak_bytes

        heur_k = str(heur_res.k)
        heur_time = f"{heur_res.runtime_sec:.4f}"
        print(
            f"{gp.name:<12} | {gp.num_vertices:<5} | {gp.num_edges:<5} | {lb:<5} | "
            f"{exact_k:<9} | {exact_status:<12} | {heur_k:<8} | {exact_time_disp:<10} | "
            f"{heur_time:<9} | {heur_res.is_valid}"
        )

        results.append(
            {
                "Graph": gp.name,
                "n": n,
                "p": p,
                "Order_V": gp.num_vertices,
                "Size_E": gp.num_edges,
                "Lower_Bound": lb,
                "Exact_k": exact_k,
                "Exact_Status": exact_status,
                "Exact_Time_s": exact_time,
                "Heuristic_k": heur_res.k,
                "Heuristic_Time_s": heur_res.runtime_sec,
                "Heuristic_Memory_KB": total_peak_bytes / 1024,
                "Valid": heur_res.is_valid,
                "Asim_Complete_Ref_Log": gp.reference_bound_asim_log(),
            }
        )

    return results


if __name__ == "__main__":
    benchmark_graph_labeling()
