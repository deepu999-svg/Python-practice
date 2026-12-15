nums = [10, 20, 30]

# 1. append(x): Add to the end
nums.append(40)               # [10, 20, 30, 40]

# 2. extend(iterable): Add multiple items from another iterable
nums.extend([50, 60])         # [10, 20, 30, 40, 50, 60]

# 3. insert(i, x): Insert at a specific index
nums.insert(1, 15)            # [10, 15, 20, 30, 40, 50, 60]

# 4. remove(x): Remove first matching value
nums.remove(15)               # [10, 20, 30, 40, 50, 60]

# 5. pop([i]): Remove and return item at index (default: last)
last_item = nums.pop() 
print(last_item)       # last_item = 60; nums = [10, 20, 30, 40, 50]

# 6. index(x): Find index of first matching value
pos = nums.index(30)          # pos = 2

# 7. count(x): Count occurrences of a value
ones = [1, 2, 1, 3].count(1)  # ones = 2

# 8. sort(): Sort in place (ascending by default)
unsorted = [3, 1, 4, 2]
unsorted.sort()               # [1, 2, 3, 4]

# 9. reverse(): Reverse order in place
unsorted.reverse()            # [4, 3, 2, 1]

# 10. copy(): Create a shallow copy
nums_copy = nums.copy()       # [10, 20, 30, 40, 50]

# 11. clear(): Empty the list
nums_copy.clear()             # []
