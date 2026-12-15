a = {1, 2, 3}
b = {3, 4, 5}

# --- Modifying Methods ---
# 1. add(x): Add a single element
a.add(4)                            # {1, 2, 3, 4}

# 2. update(*others): Add multiple elements
a.update([5, 6])                    # {1, 2, 3, 4, 5, 6}

# 3. remove(x): Remove element (raises KeyError if missing)
a.remove(6)                         # {1, 2, 3, 4, 5}

# 4. discard(x): Remove element safely (no error if missing)
a.discard(99)                       # {1, 2, 3, 4, 5}

# 5. pop(): Remove and return an arbitrary element
removed = a.pop()                   # removed = 1 (usually); a = {2, 3, 4, 5}

# 6. copy(): Create a shallow copy
a_copy = a.copy()                   # {2, 3, 4, 5}

# 7. clear(): Remove all elements
a_copy.clear()                      # set()

# --- Mathematical Operations (Return a new set) ---
s1 = {1, 2, 3}
s2 = {3, 4, 5}

# 8. union(): All unique elements from both
print(s1.union(s2))                 # {1, 2, 3, 4, 5}

# 9. intersection(): Only elements in both
print(s1.intersection(s2))          # {3}

# 10. difference(): Elements in s1 but NOT in s2
print(s1.difference(s2))            # {1, 2}

# 11. symmetric_difference(): Elements in either, but NOT both
print(s1.symmetric_difference(s2))  # {1, 2, 4, 5}

# --- In-Place Mathematical Updates (Modify s1 directly) ---
# 12. intersection_update(): Keep only shared elements
temp = {1, 2, 3}
temp.intersection_update(s2)        # temp becomes {3}

# 13. difference_update(): Remove elements found in s2
temp = {1, 2, 3}
temp.difference_update(s2)          # temp becomes {1, 2}

# 14. symmetric_difference_update(): Keep only non-shared elements
temp = {1, 2, 3}
temp.symmetric_difference_update(s2)# temp becomes {1, 2, 4, 5}

# --- Boolean Checks ---
# 15. issubset(): Are all items of {1, 2} inside s1?
print({1, 2}.issubset(s1))          # True

# 16. issuperset(): Does s1 contain all items of {1, 2}?
print(s1.issuperset({1, 2}))        # True

# 17. isdisjoint(): Do the two sets have ZERO elements in common?
print(s1.isdisjoint({8, 9}))        # True
