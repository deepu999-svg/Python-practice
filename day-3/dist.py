user = {"name": "Kiran", "age": 24}

# 1. get(key, default): Safe lookup without KeyError
role = user.get("role", "Student")  # "Student"

# 2. keys(): View all keys
print(list(user.keys()))            # ['name', 'age']

# 3. values(): View all values
print(list(user.values()))          # ['Kiran', 24]

# 4. items(): View all (key, value) tuple pairs
print(list(user.items()))           # [('name', 'Kiran'), ('age', 24)]

# 5. update(other): Merge/overwrite key-value pairs
user.update({"age": 25, "city": "Hyderabad"})
# user is now {'name': 'Kiran', 'age': 25, 'city': 'Hyderabad'}

# 6. setdefault(key, default): Return value if key exists; else insert & return default
user.setdefault("country", "India") # Inserts 'country': 'India', returns 'India'
user.setdefault("name", "Ravi")     # 'name' exists, so it keeps & returns 'Kiran'

# 7. pop(key): Remove key and return its value
age = user.pop("age")               # age = 25

# 8. popitem(): Remove and return the last inserted (key, value) pair
last_pair = user.popitem()          # ('country', 'India')

# 9. copy(): Create a shallow copy
user_copy = user.copy()             # {'name': 'Kiran', 'city': 'Hyderabad'}

# 10. clear(): Remove all items
user_copy.clear()                   # {}

# 11. fromkeys(iterable, value): Create a new dict from keys with a default value
keys = ["math", "science", "english"]
marks = dict.fromkeys(keys, 0)      # {'math': 0, 'science': 0, 'english': 0}



