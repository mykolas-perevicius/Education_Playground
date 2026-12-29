"""
Lets clean up some errors
"""


# TODO: Section 1.1:

# Run the code below to find what type of error you are encountering. Then comment out the code and
# rewrite it with a new denominator to fix the error. Then print the type of error you got from the
# original problem.

try:
    number = 10 * (1/0) # FIXME
except ZeroDivisionError as error:
    print("ZeroDivisionError:", error, "Check the number example above.")

# TODO: Section 1.2:
# Again, run the code below to find what type of error you are encountering. Then define 'spam' on
# the correct line and print the error type you originally received.

try:
    equation = 4 + spam * 3 # FIXME
except NameError as error:
    print("NameError:", error, "Check the equation example above.")

# TODO: Section 1.3:
# Finally, run the code below to find what type of error you are encountering. Change the code so that
# our '2 + 2' addition works and print the error type you originally received.

try:
    twotwo = '2' + 2 # FIXME
except TypeError as error:
    print("TypeError:", error, "Check the twotwo example above.")

if __name__ == "__main__":
    print("Practice: open this file in your editor, complete each TODO and run it again.")
