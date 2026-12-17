"""
LESSON 17 - Heaps and Graphs
============================

Two data structures that show up in interviews AND in real software:
heaps (priority queues: "always give me the most urgent thing") and
graphs (maps, social networks, course prerequisites, game levels).
"""

import heapq
from collections import deque

# ---------------------------------------------------------------------------
# 1. Heaps with heapq
# ---------------------------------------------------------------------------
# A heap is a list kept in a special order so the SMALLEST item is always
# at index 0. Adding or removing takes O(log n) instead of re-sorting.
# Java: PriorityQueue<Integer>. Python: a plain list + heapq functions.
heap = []
for n in [5, 1, 8, 3]:
    heapq.heappush(heap, n)
print(heap[0])                    # 1 - smallest, always at the front
print(heapq.heappop(heap))        # 1
print(heapq.heappop(heap))        # 3

data = [9, 4, 7, 1]
heapq.heapify(data)               # turn an existing list into a heap, O(n)
print(heapq.nsmallest(2, [9, 4, 7, 1]), heapq.nlargest(2, [9, 4, 7, 1]))

# Priority queue: push (priority, item) tuples. Tuples compare by their
# first element first, so the lowest priority number comes out first.
tasks = []
heapq.heappush(tasks, (2, "email"))
heapq.heappush(tasks, (1, "fix bug"))
heapq.heappush(tasks, (3, "lunch"))
print(heapq.heappop(tasks))       # (1, 'fix bug')

# heapq is a MIN-heap only. For a max-heap, push negative numbers:
#   heapq.heappush(h, -score)  ...  -heapq.heappop(h)

# ---------------------------------------------------------------------------
# 2. Graphs as adjacency lists
# ---------------------------------------------------------------------------
# A graph is nodes connected by edges. In Python, a dict mapping each node
# to its neighbors is all you need:
graph = {
    "A": ["B", "C"],
    "B": ["A", "D"],
    "C": ["A", "D"],
    "D": ["B", "C", "E"],
    "E": ["D"],
}
#   A -- B
#   |    |
#   C -- D -- E
#
# Directed graph (one-way edges): only list the edge on the "from" side.
# Weighted graph (distances, costs): store (neighbor, weight) pairs.

# ---------------------------------------------------------------------------
# 3. Breadth-first search (BFS): explore in rings, nearest first
# ---------------------------------------------------------------------------
# Uses a QUEUE (deque, lesson 10). Finds SHORTEST paths when edges are
# unweighted, because it reaches every distance-1 node before distance 2.
def bfs_order(graph, start):
    visited = {start}               # a set: O(1) "have I been here?"
    queue = deque([start])
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                visited.add(neighbor)    # mark when ADDING, not when popping
                queue.append(neighbor)
    return order

print(bfs_order(graph, "A"))       # ['A', 'B', 'C', 'D', 'E']

# ---------------------------------------------------------------------------
# 4. Depth-first search (DFS): go as deep as possible, then back up
# ---------------------------------------------------------------------------
# Uses recursion (or a list as a stack). Good for "is it connected?",
# counting regions, cycle detection, and backtracking (lesson 16).
def dfs_order(graph, node, visited=None):
    if visited is None:
        visited = []
    visited.append(node)
    for neighbor in graph[node]:
        if neighbor not in visited:
            dfs_order(graph, neighbor, visited)
    return visited

print(dfs_order(graph, "A"))       # ['A', 'B', 'D', 'C', 'E']

# The #1 graph bug: forgetting `visited`, so A -> B -> A -> B ... forever.

# ---------------------------------------------------------------------------
# 5. Grids are graphs too
# ---------------------------------------------------------------------------
# In a 2D grid, each cell's neighbors are up/down/left/right:
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
# for dr, dc in DIRECTIONS:
#     r2, c2 = r + dr, c + dc
#     if 0 <= r2 < rows and 0 <= c2 < cols: ...   # stay on the board
# Your football game's lanes could be modeled exactly like this.

# ---------------------------------------------------------------------------
# 6. Dijkstra's algorithm: shortest paths with weights = BFS + a heap
# ---------------------------------------------------------------------------
# Always expand the closest unfinished node next. A heap makes "closest
# next" fast. This (and its relatives) is what map apps use for routing.
#   distances = {start: 0}
#   heap = [(0, start)]
#   while heap:
#       dist, node = heappop(heap)
#       if dist > distances[node]: continue        # stale entry, skip
#       for neighbor, weight in graph[node]:
#           new = dist + weight
#           if new < distances.get(neighbor, infinity):
#               distances[neighbor] = new
#               heappush(heap, (new, neighbor))


# ===========================================================================
# EXERCISES
# ===========================================================================

def k_largest(nums, k):
    """1. The k largest numbers, biggest first, using heapq.
    k_largest([3, 1, 9, 7, 5], 2) -> [9, 7]
    """
    raise NotImplementedError


def merge_sorted_lists(lists):
    """2. Merge several already-sorted lists into one sorted list using a
    heap of (value, list_index, item_index) tuples. Don't call sorted()
    or .sort(). (This is how databases merge sorted files too big for memory.)
    merge_sorted_lists([[1, 4], [2, 5], [3]]) -> [1, 2, 3, 4, 5]
    """
    raise NotImplementedError


def shortest_path_length(graph, start, goal):
    """3. Fewest edges from start to goal (BFS), or -1 if unreachable.
    With the lesson's graph: shortest_path_length(graph, "A", "E") -> 3
    """
    raise NotImplementedError


def count_islands(grid):
    """4. grid is a list of strings of "1" (land) and "0" (water). Count
    the islands: groups of land connected up/down/left/right.
    ["110",
     "100",
     "001"]  -> 2
    """
    raise NotImplementedError


def course_order(prereqs):
    """5. prereqs maps each course to the list of courses you must take
    first: {"CS110": ["CS101"], "CS101": [], ...}. Return an order to take
    every course in so that prerequisites always come first, or None if
    that's impossible (a cycle, like A needs B and B needs A).
    Every course appears as a key.
    Hint (Kahn's algorithm): count each course's unmet prerequisites.
    Start a queue with the courses that have zero. Each time you take one,
    lower the count of courses that depend on it, and queue any that reach 0.
    If you can't take every course, there's a cycle.
    """
    raise NotImplementedError


def dijkstra(graph, start):
    """6. graph maps node -> list of (neighbor, weight). Return a dict of
    the shortest distance from start to every node you can reach.
    {"A": [("B", 4), ("C", 1)], "C": [("B", 2)], "B": []}
        -> {"A": 0, "C": 1, "B": 3}
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_merge():
        assert merge_sorted_lists([[1, 4], [2, 5], [3]]) == [1, 2, 3, 4, 5]
        assert merge_sorted_lists([[], [1, 1], [0]]) == [0, 1, 1]
        assert merge_sorted_lists([]) == []

    def t_course():
        catalog = {"CS101": [], "CS110": ["CS101"], "CS210": ["CS110", "MATH226"],
                   "MATH226": [], "CS220": ["CS210"]}
        order = course_order(catalog)
        assert order is not None and sorted(order) == sorted(catalog), "every course once"
        position = {c: i for i, c in enumerate(order)}
        for course, needs in catalog.items():
            for need in needs:
                assert position[need] < position[course], f"{need} must come before {course}"
        assert course_order({"A": ["B"], "B": ["A"]}) is None, "cycle should give None"

    def t_dijkstra():
        g = {"A": [("B", 4), ("C", 1)], "C": [("B", 2), ("D", 7)], "B": [("D", 1)], "D": [], "Z": []}
        assert dijkstra(g, "A") == {"A": 0, "C": 1, "B": 3, "D": 4}

    return [
        ("k_largest", lambda: k_largest([3, 1, 9, 7, 5], 2) == [9, 7]),
        ("merge_sorted_lists", t_merge),
        ("shortest_path_length", lambda: shortest_path_length(graph, "A", "E") == 3
                                         and shortest_path_length(graph, "A", "A") == 0
                                         and shortest_path_length({"X": [], "Y": []}, "X", "Y") == -1),
        ("count_islands", lambda: count_islands(["110", "100", "001"]) == 2
                                  and count_islands(["111", "010", "111"]) == 1
                                  and count_islands([]) == 0),
        ("course_order", t_course),
        ("dijkstra", t_dijkstra),
    ]


# Further reading / practice:
#   heapq docs: https://docs.python.org/3/library/heapq.html
#   LeetCode: 215 Kth Largest, 23 Merge k Sorted Lists, 200 Number of Islands,
#   207/210 Course Schedule, 743 Network Delay Time (Dijkstra)

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
