"""Solutions for lesson 16."""


def flatten(nested):
    result = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result


def climb_stairs(n):
    # ways(n) = ways(n - 1) + ways(n - 2): your last move was a 1-step or a 2-step.
    one_back, two_back = 1, 1            # ways(1), ways(0)
    for _ in range(n - 1):
        one_back, two_back = one_back + two_back, one_back
    return one_back


def coin_change(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount            # dp[a] = fewest coins for amount a
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a and dp[a - coin] + 1 < dp[a]:
                dp[a] = dp[a - coin] + 1
    return dp[amount] if dp[amount] != INF else -1


def longest_common_subsequence(a, b):
    dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[len(a)][len(b)]


def permutations(items):
    results = []
    current = []
    used = [False] * len(items)

    def explore():
        if len(current) == len(items):
            results.append(current.copy())
            return
        for i, item in enumerate(items):
            if not used[i]:
                used[i] = True               # choose
                current.append(item)
                explore()                    # explore
                current.pop()                # un-choose
                used[i] = False

    explore()
    return results


def n_queens(n):
    cols, diag1, diag2 = set(), set(), set()

    def place(row):
        if row == n:
            return 1
        count = 0
        for col in range(n):
            if col in cols or (row - col) in diag1 or (row + col) in diag2:
                continue
            cols.add(col); diag1.add(row - col); diag2.add(row + col)
            count += place(row + 1)
            cols.remove(col); diag1.remove(row - col); diag2.remove(row + col)
        return count

    return place(0)
