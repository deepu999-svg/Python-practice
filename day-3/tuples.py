colors = ("red", "blue", "red", "green")

# 1. count(x): Count how many times a value appears
red_count = colors.count("red")     # 2

# 2. index(x): Find the first index of a value
blue_idx = colors.index("blue")     # 1
print(blue_idx)
print(colors.__sizeof__())                    # 1