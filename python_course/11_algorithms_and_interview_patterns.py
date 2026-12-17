"""
LESSON 11 - Algorithms and Interview Patterns
=============================================

Interview problems (LeetCode etc.) reuse a small set of patterns. Learn
the patterns and most "medium" problems turn into "which pattern is this?"
You did "Add Two Numbers" earlier - this lesson gives you the toolkit.
"""

# ---------------------------------------------------------------------------
# 1. Big-O in one minute
# ---------------------------------------------------------------------------
# Big-O describes how the work grows as the input (n) grows.
#   O(1)        constant      dict lookup, list[i], append
#   O(log n)    logarithmic   binary search (halve the problem each step)
#   O(n)        linear        one loop over the data, `x in list`
#   O(n log n)                sorting
#   O(n^2)      quadratic     a loop inside a loop over the same data
#
# Python costs worth memorizing:
#   x in list  -> O(n)  (checks one by one)
#   x in set   -> O(1)  (hashing)       <- this alone fixes many slow solutions
#   x in dict  -> O(1)
#   list.insert(0, x) / list.pop(0) -> O(n);  deque.appendleft/popleft -> O(1)

# ---------------------------------------------------------------------------
# PATTERN 1: Hash map - "have I seen what I need?"
# ---------------------------------------------------------------------------
# Two Sum: find indexes of two numbers adding to target.
# Brute force checks every pair: O(n^2). With a dict: O(n).
def two_sum(nums, target):
    seen = {}                          # value -> index
    for i, n in enumerate(nums):
        need = target - n
        if need in seen:               # O(1) check
            return [seen[need], i]
        seen[n] = i
    return []

print(two_sum([2, 7, 11, 15], 9))      # [0, 1]

# ---------------------------------------------------------------------------
# PATTERN 2: Two pointers - walk inward from both ends
# ---------------------------------------------------------------------------
# Works on sorted arrays or anything symmetric (palindromes).
def pair_sum_sorted(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return [left, right]
        if total < target:
            left += 1                  # need bigger: move left pointer up
        else:
            right -= 1                 # need smaller: move right pointer down
    return []

print(pair_sum_sorted([1, 3, 4, 6, 9], 10))

# ---------------------------------------------------------------------------
# PATTERN 3: Sliding window - a moving section of a list
# ---------------------------------------------------------------------------
# Max sum of any k consecutive numbers. Instead of re-adding k numbers each
# time (O(n*k)), slide: add the new number, subtract the one that left.
def max_window_sum(nums, k):
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        best = max(best, window)
    return best

print(max_window_sum([1, 4, 2, 10, 2, 3], 2))   # 12

# ---------------------------------------------------------------------------
# PATTERN 4: Stack - last in, first out (just use a list)
# ---------------------------------------------------------------------------
# Great for matching things up: brackets, undo, "previous greater element".
stack = []
stack.append(1)        # push
stack.append(2)
print(stack.pop())     # 2 - pop takes the most recent

# ---------------------------------------------------------------------------
# PATTERN 5: Binary search - halve a SORTED list each step, O(log n)
# ---------------------------------------------------------------------------
def binary_search_demo(sorted_nums, target):
    lo, hi = 0, len(sorted_nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_nums[mid] == target:
            return mid
        if sorted_nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

# ---------------------------------------------------------------------------
# PATTERN 6: Linked lists (you met ListNode in "Add Two Numbers")
# ---------------------------------------------------------------------------
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def build(values):                    # helper: Python list -> linked list
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head

def to_list(node):                    # helper: linked list -> Python list
    out = []
    while node:
        out.append(node.val)
        node = node.next
    return out

print(to_list(build([1, 2, 3])))

# Reversing a linked list is THE classic pointer exercise. The idea: walk
# the list, and flip each node's .next to point backward. You'll need
# three names: prev, current, and the saved next node.

# ---------------------------------------------------------------------------
# How to attack a problem
# ---------------------------------------------------------------------------
#   1. Do a tiny example by hand. Write the expected answer down.
#   2. Write the brute force first if you can - it's a valid start.
#   3. Ask: "what am I recomputing?" -> hash map? window? pointers?
#   4. Check edge cases: empty input, one item, duplicates, negatives.


# ===========================================================================
# EXERCISES - aim for the time complexity in brackets
# ===========================================================================

def has_duplicate(nums):
    """True if any value appears more than once.  [O(n) - use a set]"""
    raise NotImplementedError


def first_unique_char(s):
    """Index of the first character that appears exactly once, or -1.
    first_unique_char("leetcode") -> 0     "loveleetcode" -> 2    "aabb" -> -1
    [O(n) - count first, then scan]
    """
    raise NotImplementedError


def is_clean_palindrome(s):
    """True if s is a palindrome considering only letters and digits,
    ignoring case.  "A man, a plan, a canal: Panama" -> True
    [O(n), two pointers, no building a new reversed string]
    Hint: str.isalnum()
    """
    raise NotImplementedError


def valid_brackets(s):
    """True if every (, [, { is closed by the matching bracket in the right
    order.  "([]{})" -> True    "(]" -> False    "(()" -> False
    [O(n), stack]
    """
    raise NotImplementedError


def longest_unique_substring(s):
    """Length of the longest substring with no repeated characters.
    "abcabcbb" -> 3 ("abc")    "bbbbb" -> 1    "pwwkew" -> 3
    [O(n), sliding window + a set or dict]
    """
    raise NotImplementedError


def binary_search(sorted_nums, target):
    """Index of target in the sorted list, or -1. Write it yourself (don't
    copy the demo above - close it and try).  [O(log n)]"""
    raise NotImplementedError


def reverse_linked_list(head):
    """Reverse a linked list of ListNode and return the new head.
    to_list(reverse_linked_list(build([1, 2, 3]))) -> [3, 2, 1]
    [O(n), O(1) extra space - flip pointers, don't copy values to a list]
    """
    raise NotImplementedError


# ===========================================================================
# CHECKS - don't edit below this line
# ===========================================================================
def _tests():
    def t_rev():
        assert to_list(reverse_linked_list(build([1, 2, 3]))) == [3, 2, 1]
        assert to_list(reverse_linked_list(build([7]))) == [7]
        assert reverse_linked_list(None) is None, "empty list should give None"

    return [
        ("has_duplicate", lambda: has_duplicate([1, 2, 3, 1]) is True
                                  and has_duplicate([1, 2, 3]) is False
                                  and has_duplicate([]) is False),
        ("first_unique_char", lambda: first_unique_char("leetcode") == 0
                                      and first_unique_char("loveleetcode") == 2
                                      and first_unique_char("aabb") == -1),
        ("is_clean_palindrome", lambda: is_clean_palindrome("A man, a plan, a canal: Panama")
                                        and not is_clean_palindrome("race a car")
                                        and is_clean_palindrome("")),
        ("valid_brackets", lambda: valid_brackets("([]{})") and not valid_brackets("(]")
                                   and not valid_brackets("(()") and not valid_brackets(")(")
                                   and valid_brackets("")),
        ("longest_unique_substring", lambda: longest_unique_substring("abcabcbb") == 3
                                             and longest_unique_substring("bbbbb") == 1
                                             and longest_unique_substring("pwwkew") == 3
                                             and longest_unique_substring("abba") == 2
                                             and longest_unique_substring("") == 0),
        ("binary_search", lambda: binary_search([1, 3, 5, 7, 9], 7) == 3
                                  and binary_search([1, 3, 5], 4) == -1
                                  and binary_search([], 1) == -1),
        ("reverse_linked_list", t_rev),
    ]


# Further reading / practice:
#   NeetCode roadmap (free, grouped by these exact patterns): https://neetcode.io/roadmap
#   LeetCode problems matching these exercises: 217 Contains Duplicate,
#   387 First Unique Character, 125 Valid Palindrome, 20 Valid Parentheses,
#   3 Longest Substring Without Repeating Characters, 704 Binary Search,
#   206 Reverse Linked List
#   Python operation costs: https://wiki.python.org/moin/TimeComplexity

if __name__ == "__main__":
    from checker import run
    run(__file__, _tests())
