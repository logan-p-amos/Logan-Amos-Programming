"""
LESSON 16 - Recursion, Memoization, Dynamic Programming, Backtracking
=====================================================================

You met recursion in AP CSA. This lesson pushes it to the level coding
interviews expect: recognizing overlapping subproblems, turning slow
recursion into fast DP, and searching through choices with backtracking.
"""

import functools

# ---------------------------------------------------------------------------
# 1. Recursion refresher: base case + smaller problem
# ---------------------------------------------------------------------------
def factorial(n):
    if n <= 1:                 # BASE CASE: stops the recursion
        return 1
    return n * factorial(n - 1)  # RECURSIVE CASE: a smaller version

# Every call waits on the "call stack" until the one below it returns.
# Python limits the stack depth (about 1000 by default):
import sys
print("recursion limit:", sys.getrecursionlimit())
# factorial(5000) would raise RecursionError. Java has the same issue
# (StackOverflowError). Deep problems need loops or a manual stack.

# Recursion shines on things that are recursive by nature: nested lists,
# folders inside folders, trees, and "try every option" problems.
def total_nested(items):
    total = 0
    for item in items:
        if isinstance(item, list):
            total += total_nested(item)      # recurse into the sub-list
        else:
            total += item
    return total

print(total_nested([1, [2, [3, 4]], 5]))     # 15

# ---------------------------------------------------------------------------
# 2. The problem: overlapping subproblems
# ---------------------------------------------------------------------------
calls = 0
def slow_fib(n):
    global calls
    calls += 1
    if n < 2:
        return n
    return slow_fib(n - 1) + slow_fib(n - 2)

slow_fib(25)
print("slow_fib(25) made", calls, "calls")   # about 250,000 calls!
# slow_fib(23) gets computed twice, slow_fib(22) three times, ... The same
# answers are recomputed over and over. The work grows exponentially.

# ---------------------------------------------------------------------------
# 3. Fix #1: memoization (top-down) - remember answers
# ---------------------------------------------------------------------------
def memo_fib(n, memo=None):
    if memo is None:
        memo = {}                     # lesson 01: never a mutable default!
    if n < 2:
        return n
    if n not in memo:
        memo[n] = memo_fib(n - 1, memo) + memo_fib(n - 2, memo)
    return memo[n]

@functools.cache                      # the built-in way (lesson 09)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

print(fib(90))                        # instant: each n is computed once

# ---------------------------------------------------------------------------
# 4. Fix #2: tabulation (bottom-up) - build answers from the smallest up
# ---------------------------------------------------------------------------
def table_fib(n):
    if n < 2:
        return n
    dp = [0] * (n + 1)                # dp[i] = answer for i
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]

# No recursion, so no recursion limit. Often you only need the last few
# entries, so the table shrinks to a couple of variables (lesson 08's
# fibonacci generator did exactly that).

# ---------------------------------------------------------------------------
# 5. How to solve a DP problem
# ---------------------------------------------------------------------------
#   1. Define the state in words: "dp[i] = the best answer using the first i ..."
#   2. Write the recurrence: how dp[i] comes from smaller states.
#   3. Base cases.
#   4. Order: compute small states before the states that need them.
#
# Example: minimum coins to make an amount (coins 1, 3, 4; amount 6).
#   dp[a] = fewest coins that sum to a
#   dp[a] = 1 + min(dp[a - coin]) over every coin <= a
#   dp[0] = 0
#   Greedy (take the biggest coin first) gives 4+1+1 = 3 coins, but
#   DP finds 3+3 = 2 coins. That's why DP exists.

# ---------------------------------------------------------------------------
# 6. Backtracking: try a choice, recurse, undo the choice
# ---------------------------------------------------------------------------
def subsets_summing_to(nums, target):
    results = []
    chosen = []

    def explore(start, remaining):
        if remaining == 0:
            results.append(chosen.copy())   # copy! chosen keeps changing (lesson 01)
            return
        for i in range(start, len(nums)):
            if nums[i] > remaining:
                continue                    # prune: this can't work
            chosen.append(nums[i])          # 1. choose
            explore(i + 1, remaining - nums[i])   # 2. explore
            chosen.pop()                    # 3. un-choose

    explore(0, target)
    return results

print(subsets_summing_to([1, 2, 3, 4], 5))  # [[1, 4], [2, 3]]
# Sudoku solvers, N-Queens, word search, and maze solvers all use this
# choose / explore / un-choose pattern.


# ===========================================================================
# EXERCISES
# ===========================================================================

def flatten(nested):
    """1. Flatten lists nested to ANY depth into one list.
    flatten([1, [2, [3, [4]]], 5]) -> [1, 2, 3, 4, 5]
    """
    raise NotImplementedError


def climb_stairs(n):
    """2. You can climb 1 or 2 steps at a time. How many different ways
    are there to reach step n? (climb_stairs(3) -> 3: 1+1+1, 1+2, 2+1)
    Must handle n = 80 instantly - plain recursion won't finish.
    """
    raise NotImplementedError


def coin_change(coins, amount):
    """3. Fewest coins that add up to amount, or -1 if impossible.
    coin_change([1, 3, 4], 6) -> 2      coin_change([2], 3) -> -1
    coin_change([5], 0) -> 0
    """
    raise NotImplementedError


def longest_common_subsequence(a, b):
    """4. Length of the longest sequence of characters that appears in
    both strings in the same order (not necessarily next to each other).
    lcs("abcde", "ace") -> 3 ("ace")
    State: dp[i][j] = LCS of a[:i] and b[:j]
      if a[i-1] == b[j-1]: dp[i][j] = dp[i-1][j-1] + 1
      else:                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    (This algorithm is how `git diff` figures out what changed.)
    """
    raise NotImplementedError


def permutations(items):
    """5. Every ordering of the items, using backtracking (no itertools).
    permutations([1, 2, 3]) -> 6 lists, any order
    """
    raise NotImplementedError


def n_queens(n):
    """6. Count the ways to place n queens on an n x n board so that no
    two attack each other (same row, column, or diagonal).
    n_queens(4) -> 2      n_queens(8) -> 92
    Hint: place one queen per row. Track used columns, used
    "row - col" diagonals, and used "row + col" diagonals in three sets.
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    import time

    def t_stairs():
        assert climb_stairs(1) == 1 and climb_stairs(3) == 3 and climb_stairs(5) == 8
        start = time.perf_counter()
        assert climb_stairs(80) == 37889062373143906
        assert time.perf_counter() - start < 1, "too slow - memoize or use a table"

    def t_perms():
        result = permutations([1, 2, 3])
        assert sorted(map(tuple, result)) == [(1, 2, 3), (1, 3, 2), (2, 1, 3),
                                              (2, 3, 1), (3, 1, 2), (3, 2, 1)]
        assert permutations([]) == [[]], "the empty list has one ordering: []"

    return [
        ("flatten", lambda: flatten([1, [2, [3, [4]]], 5]) == [1, 2, 3, 4, 5]
                            and flatten([[], [[]]]) == []),
        ("climb_stairs", t_stairs),
        ("coin_change", lambda: coin_change([1, 3, 4], 6) == 2 and coin_change([2], 3) == -1
                                and coin_change([5], 0) == 0
                                and coin_change([1, 5, 10, 25], 63) == 6),
        ("longest_common_subsequence", lambda: longest_common_subsequence("abcde", "ace") == 3
                                               and longest_common_subsequence("abc", "def") == 0
                                               and longest_common_subsequence("", "a") == 0),
        ("permutations", t_perms),
        ("n_queens", lambda: n_queens(1) == 1 and n_queens(4) == 2 and n_queens(8) == 92),
    ]


# Further reading / practice (LeetCode numbers):
#   70 Climbing Stairs, 322 Coin Change, 1143 Longest Common Subsequence,
#   46 Permutations, 51/52 N-Queens, 78 Subsets
#   NeetCode "1-D DP", "2-D DP", and "Backtracking" sections: https://neetcode.io/roadmap

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
