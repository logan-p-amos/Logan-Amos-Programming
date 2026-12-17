"""Solutions for lesson 11."""
from collections import Counter


class ListNode:                     # copied from the lesson so this file runs alone
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


def build(values):
    head = None
    for v in reversed(values):
        head = ListNode(v, head)
    return head


def to_list(node):
    out = []
    while node:
        out.append(node.val)
        node = node.next
    return out


def has_duplicate(nums):
    seen = set()
    for n in nums:
        if n in seen:
            return True
        seen.add(n)
    return False
    # one-liner: return len(set(nums)) != len(nums)


def first_unique_char(s):
    counts = Counter(s)
    for i, ch in enumerate(s):
        if counts[ch] == 1:
            return i
    return -1


def is_clean_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if not s[left].isalnum():
            left += 1
        elif not s[right].isalnum():
            right -= 1
        else:
            if s[left].lower() != s[right].lower():
                return False
            left += 1
            right -= 1
    return True


def valid_brackets(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack          # leftover openers mean something wasn't closed


def longest_unique_substring(s):
    last_seen = {}            # char -> last index it appeared at
    start = 0                 # left edge of the window
    best = 0
    for i, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= start:
            start = last_seen[ch] + 1       # jump past the repeat
        last_seen[ch] = i
        best = max(best, i - start + 1)
    return best


def binary_search(sorted_nums, target):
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


def reverse_linked_list(head):
    prev = None
    current = head
    while current:
        nxt = current.next     # save the rest of the list
        current.next = prev    # flip the pointer backward
        prev = current         # move both one step forward
        current = nxt
    return prev                # prev ends on the old tail = new head
