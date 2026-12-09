x = input("Enter the x value to check:")

# Collatz conjecture:
# Starting with any positive integer,
# If the number is even, divide that number by 2
# If the number is odd, multiply that number by 3 and add 1
# With these rules,
# All these numbers will always lead to 1

# Increment number before loop
# x += 1  # Number in question
y = int(x)   # Number to work with
z = 0   # Number that tracks how many iterations it takes to reach 1

# Loop until number equals 1
while y != 1:
    # If a number is odd, take x * 3 + 1
    if y % 2 != 0: # x is not even
        y = (y * 3) + 1
        print("(y * 3) + 1 =", y)
    # If a number is even, take x / 2
    else: # x is even
        y = y / 2
        print("y / 2 =", y)
    # We want to know how many iterations it takes for the number to reach 1
    z += 1

# Print result
print("Steps: ", z)
input("Press any key to exit")