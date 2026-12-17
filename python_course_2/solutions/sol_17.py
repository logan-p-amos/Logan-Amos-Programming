"""Solutions for lesson 17."""
import heapq
from collections import deque


def k_largest(nums, k):
    return heapq.nlargest(k, nums)


def merge_sorted_lists(lists):
    heap = []
    for li, lst in enumerate(lists):
        if lst:
            heapq.heappush(heap, (lst[0], li, 0))
    merged = []
    while heap:
        value, li, i = heapq.heappop(heap)
        merged.append(value)
        if i + 1 < len(lists[li]):
            heapq.heappush(heap, (lists[li][i + 1], li, i + 1))
    return merged


def shortest_path_length(graph, start, goal):
    visited = {start}
    queue = deque([(start, 0)])
    while queue:
        node, dist = queue.popleft()
        if node == goal:
            return dist
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, dist + 1))
    return -1


def count_islands(grid):
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    seen = set()

    def sink(r, c):                        # DFS with an explicit stack
        stack = [(r, c)]
        while stack:
            r, c = stack.pop()
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1" \
                        and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    stack.append((nr, nc))

    islands = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in seen:
                islands += 1
                seen.add((r, c))
                sink(r, c)
    return islands


def course_order(prereqs):
    unmet = {course: len(needs) for course, needs in prereqs.items()}
    unlocks = {course: [] for course in prereqs}      # course -> courses that need it
    for course, needs in prereqs.items():
        for need in needs:
            unlocks[need].append(course)

    queue = deque(c for c, n in unmet.items() if n == 0)
    order = []
    while queue:
        course = queue.popleft()
        order.append(course)
        for nxt in unlocks[course]:
            unmet[nxt] -= 1
            if unmet[nxt] == 0:
                queue.append(nxt)
    return order if len(order) == len(prereqs) else None


def dijkstra(graph, start):
    distances = {start: 0}
    heap = [(0, start)]
    while heap:
        dist, node = heapq.heappop(heap)
        if dist > distances[node]:
            continue                          # an outdated entry
        for neighbor, weight in graph.get(node, []):
            new = dist + weight
            if new < distances.get(neighbor, float("inf")):
                distances[neighbor] = new
                heapq.heappush(heap, (new, neighbor))
    return distances
