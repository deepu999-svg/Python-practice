def greet(name):
    print("Hello", name)

def add(a, b):
    return a + b

greet("Deepu")
result = add(2, 3)
print(result)
print(add(10, 5) * 2)

x = greet("Ravi")
print(x)

def power(base, exp=2):
    return base ** exp

print(power(5))
print(power(2, 3))

def change():
    y = 10

change()
print(y)