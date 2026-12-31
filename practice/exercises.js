const pythonExercises = [
  {
    "id": "math",
    "title": "Math display",
    "goal": "Print the answers to 15 + 27, 100 − 42 and 8 × 7, one per line.",
    "starter": "print(15 + 27)\n# Subtract 42 from 100\n\n# Multiply 8 by 7\n",
    "hint": "Use a separate print() for each calculation. Python uses * for multiplication.",
    "solution": "print(15 + 27)\nprint(100 - 42)\nprint(8 * 7)",
    "expected": "42\n58\n56",
    "advice": "Print each result on its own line without labels.",
    "lesson": "easy/01_introduction_to_python"
  },
  {
    "id": "stars",
    "title": "Star pattern",
    "goal": "Print five rows of stars, starting with * and adding one star per row.",
    "starter": "print(\"*\")\nprint(\"**\")\n# Add three more rows\n",
    "hint": "You can repeat a string with multiplication. Try print(\"*\" * 3).",
    "solution": "print(\"*\")\nprint(\"**\")\nprint(\"***\")\nprint(\"****\")\nprint(\"*****\")",
    "expected": "*\n**\n***\n****\n*****",
    "advice": "The row number tells you how many stars to print, with no spaces.",
    "lesson": "easy/01_introduction_to_python"
  },
  {
    "id": "types",
    "title": "Type conversion",
    "goal": "Convert \"100\" to an integer, add 50 and print the sum.",
    "starter": "text = \"100\"\n# Convert text to a number\nnumber = 0\nprint(number + 50)",
    "hint": "int() turns a string of digits into a whole number.",
    "solution": "text = \"100\"\nnumber = int(text)\nprint(number + 50)",
    "expected": "150",
    "advice": "Replace 0 with int(text) before adding 50.",
    "lesson": "easy/02_variables_and_data_types"
  },
  {
    "id": "degrees",
    "title": "Temperature converter",
    "goal": "Convert 77°F to Celsius and print a whole number without units.",
    "starter": "fahrenheit = 77\ncelsius = 0\nprint(int(celsius))",
    "hint": "Subtract 32 first, then multiply by 5 and divide by 9.",
    "solution": "fahrenheit = 77\ncelsius = (fahrenheit - 32) * 5 / 9\nprint(int(celsius))",
    "expected": "25",
    "advice": "Use parentheses around the subtraction and int() for the final value.",
    "lesson": "easy/02_variables_and_data_types"
  },
  {
    "id": "parity",
    "title": "Even or odd",
    "goal": "Use the remainder of 17 divided by 2 to print Even! or Odd!.",
    "starter": "number = 17\nif number == 0:\n    print(\"Even!\")\nelse:\n    print(\"Try again\")",
    "hint": "number % 2 gives the remainder. Even numbers leave zero.",
    "solution": "number = 17\nif number % 2 == 0:\n    print(\"Even!\")\nelse:\n    print(\"Odd!\")",
    "expected": "Odd!",
    "advice": "17 leaves a remainder of 1. Check the else branch and include the exclamation mark.",
    "lesson": "easy/03_basic_operations_and_conditionals"
  },
  {
    "id": "age",
    "title": "Age groups",
    "goal": "Print Child for ages 0–12, Teenager for 13–19 or Adult for 20–64. Test age 13.",
    "starter": "age = 13\nif age <= 13:\n    print(\"Child\")\n# Add the other two groups",
    "hint": "Use elif for the second test. The first group ends at 12.",
    "solution": "age = 13\nif age <= 12:\n    print(\"Child\")\nelif age <= 19:\n    print(\"Teenager\")\nelse:\n    print(\"Adult\")",
    "expected": "Teenager",
    "advice": "The first teenage year is 13. Check the boundary in your first condition.",
    "lesson": "easy/03_basic_operations_and_conditionals"
  },
  {
    "id": "grades",
    "title": "Grade predictor",
    "goal": "Write grade(hours) starting at 40 and adding 10 per hour. Print grade(5).",
    "starter": "def grade(hours):\n    return 40\n\nprint(grade(5))",
    "hint": "Multiply the hours by 10, then add the starting grade.",
    "solution": "def grade(hours):\n    return 40 + 10 * hours\n\nprint(grade(5))",
    "expected": "90",
    "advice": "Return the starting grade plus the points for every hour.",
    "tests": [
      [
        "grade",
        0,
        40
      ],
      [
        "grade",
        3,
        70
      ],
      [
        "grade",
        10,
        140
      ]
    ],
    "lesson": "easy/04_intro_to_ai_and_ml"
  },
  {
    "id": "movies",
    "title": "Movie classifier",
    "goal": "Make genre(text) return Comedy for “funny” and Drama otherwise. Print the sample result.",
    "starter": "def genre(text):\n    return \"Drama\"\n\nprint(genre(\"A funny spy\"))",
    "hint": "Use if \"funny\" in text: to look for a word inside the description.",
    "solution": "def genre(text):\n    if \"funny\" in text:\n        return \"Comedy\"\n    return \"Drama\"\n\nprint(genre(\"A funny spy\"))",
    "expected": "Comedy",
    "advice": "Check for the word funny before returning the default genre.",
    "tests": [
      [
        "genre",
        "A rainy day",
        "Drama"
      ],
      [
        "genre",
        "Very funny",
        "Comedy"
      ]
    ],
    "lesson": "easy/04_intro_to_ai_and_ml"
  },
  {
    "id": "binary",
    "title": "Binary converter",
    "goal": "Convert 25 to binary and print just the digits, without the 0b prefix.",
    "starter": "number = 25\nbits = bin(number)\nprint(bits)",
    "hint": "A slice like text[2:] skips the first two characters.",
    "solution": "number = 25\nbits = bin(number)\nprint(bits[2:])",
    "expected": "11001",
    "advice": "Keep the binary digits and slice off only the first two characters.",
    "lesson": "easy/05_computing_fundamentals"
  },
  {
    "id": "storage",
    "title": "Image storage",
    "goal": "Print the bytes in a 1920 × 1080 image using 3 bytes per pixel.",
    "starter": "width = 1920\nheight = 1080\n# Calculate the byte count\nprint(width)",
    "hint": "Multiply width by height to count the pixels, then multiply by the bytes per pixel.",
    "solution": "width = 1920\nheight = 1080\nprint(width * height * 3)",
    "expected": "6220800",
    "advice": "Count all three color channels for each pixel. Print the number without commas.",
    "lesson": "easy/05_computing_fundamentals"
  },
  {
    "id": "trim",
    "title": "Clean a title",
    "goal": "Print \"orbit\" from the padded title in lowercase, with no surrounding spaces.",
    "starter": "title = \"  ORBIT  \"\nprint(title)",
    "solution": "title = \"  ORBIT  \"\nprint(title.strip().lower())",
    "expected": "orbit",
    "hint": "Use strip() to remove spaces and lower() to change case.",
    "advice": "Use strip() to remove spaces and lower() to change case.",
    "lesson": "easy/02_variables_and_data_types"
  },
  {
    "id": "word",
    "title": "Count letters",
    "goal": "Print the number of letters in \"planet\".",
    "starter": "word = \"planet\"\nprint(word)",
    "solution": "word = \"planet\"\nprint(len(word))",
    "expected": "6",
    "hint": "len(word) counts characters, including the last one.",
    "advice": "len(word) counts characters, including the last one.",
    "lesson": "easy/05_computing_fundamentals"
  },
  {
    "id": "first",
    "title": "First task",
    "goal": "Print the first task from the list.",
    "starter": "tasks = [\"read\", \"draw\", \"play\"]\nprint(tasks)",
    "solution": "tasks = [\"read\", \"draw\", \"play\"]\nprint(tasks[0])",
    "expected": "read",
    "hint": "List positions start at zero. Use square brackets to pick one item.",
    "advice": "List positions start at zero. Use square brackets to pick one item.",
    "lesson": "easy/06_project_ideas"
  },
  {
    "id": "append",
    "title": "Add a task",
    "goal": "Add \"walk\" after \"read\" and \"draw\", then print all three words separated by spaces.",
    "starter": "tasks = [\"read\", \"draw\"]\n# Add walk\nprint(*tasks)",
    "solution": "tasks = [\"read\", \"draw\"]\ntasks.append(\"walk\")\nprint(*tasks)",
    "expected": "read draw walk",
    "hint": "append() changes the list in place. The * in print(*tasks) unpacks it.",
    "advice": "append() changes the list in place. The * in print(*tasks) unpacks it.",
    "lesson": "easy/06_project_ideas"
  },
  {
    "id": "countdown",
    "title": "Countdown",
    "goal": "Print 3, 2 and 1 in descending order, each on its own line.",
    "starter": "for n in range(3):\n    print(n)",
    "solution": "for n in range(3, 0, -1):\n    print(n)",
    "expected": "3\n2\n1",
    "hint": "Use a negative step and stop just before zero.",
    "advice": "Use a negative step and stop just before zero.",
    "lesson": "easy/06_project_ideas"
  },
  {
    "id": "total",
    "title": "Running total",
    "goal": "Print the sum of the scores 4, 7 and 9.",
    "starter": "scores = [4, 7, 9]\ntotal = 0\nfor score in scores:\n    pass\nprint(total)",
    "solution": "scores = [4, 7, 9]\ntotal = 0\nfor score in scores:\n    total += score\nprint(total)",
    "expected": "20",
    "hint": "Add each score to the running total, then print once after the loop.",
    "advice": "Add each score to the running total, then print once after the loop.",
    "lesson": "easy/06_project_ideas"
  },
  {
    "id": "double",
    "title": "Double a number",
    "goal": "Define double(n) to return twice n and print double(6).",
    "starter": "def double(n):\n    pass\n\nprint(double(6))",
    "solution": "def double(n):\n    return n * 2\n\nprint(double(6))",
    "expected": "12",
    "hint": "Return the product inside the function so print can use it.",
    "advice": "Return the product inside the function so print can use it.",
    "tests": [
      [
        "double",
        -2,
        -4
      ],
      [
        "double",
        0,
        0
      ],
      [
        "double",
        3,
        6
      ]
    ],
    "lesson": "easy/06_project_ideas"
  },
  {
    "id": "welcome",
    "title": "Personal greeting",
    "goal": "Make greet(name) return \"Hi, \" followed by the name and print greet(\"Pip\").",
    "starter": "def greet(name):\n    return \"Hi\"\n\nprint(greet(\"Pip\"))",
    "solution": "def greet(name):\n    return \"Hi, \" + name\n\nprint(greet(\"Pip\"))",
    "expected": "Hi, Pip",
    "hint": "Remember the comma and space before the name.",
    "advice": "Remember the comma and space before the name.",
    "tests": [
      [
        "greet",
        "Sky",
        "Hi, Sky"
      ],
      [
        "greet",
        "Jo",
        "Hi, Jo"
      ]
    ],
    "lesson": "easy/04_intro_to_ai_and_ml"
  },
  {
    "id": "indexfix",
    "title": "Fix the index",
    "goal": "Fix the broken list access to print the last color.",
    "starter": "colors = [\"red\", \"blue\"]\nprint(colors[2])",
    "solution": "colors = [\"red\", \"blue\"]\nprint(colors[-1])",
    "expected": "blue",
    "hint": "The last position is one less than the length, or simply -1.",
    "advice": "The last position is one less than the length, or simply -1.",
    "lesson": "easy/06_project_ideas"
  },
  {
    "id": "colon",
    "title": "Find the missing colon",
    "goal": "Fix the condition so it prints \"Go\" when the score reaches 5.",
    "starter": "score = 5\nif score >= 5\n    print(\"Go\")",
    "solution": "score = 5\nif score >= 5:\n    print(\"Go\")",
    "expected": "Go",
    "hint": "An if line ends with a colon and the next line is indented.",
    "advice": "An if line ends with a colon and the next line is indented.",
    "lesson": "easy/03_basic_operations_and_conditionals"
  },
  {
    "id": "lookup",
    "title": "Look up a price",
    "goal": "Print the price of a pen from the dictionary.",
    "starter": "prices = {\"pen\": 3, \"pad\": 7}\nprint(prices)",
    "solution": "prices = {\"pen\": 3, \"pad\": 7}\nprint(prices[\"pen\"])",
    "expected": "3",
    "hint": "Use the string key \"pen\" in square brackets.",
    "advice": "Use the string key \"pen\" in square brackets.",
    "lesson": "medium/02_data_structures"
  },
  {
    "id": "missing",
    "title": "A safe lookup",
    "goal": "Make stock(d) return the value of \"pens\" or 0 if missing. Print stock({}).",
    "starter": "def stock(d):\n    return d[\"pens\"]\n\nprint(stock({}))",
    "solution": "def stock(d):\n    return d.get(\"pens\", 0)\n\nprint(stock({}))",
    "expected": "0",
    "hint": "The second argument to get() supplies a default for a missing key.",
    "advice": "The second argument to get() supplies a default for a missing key.",
    "tests": [
      [
        "stock",
        {
          "pens": 7
        },
        7
      ],
      [
        "stock",
        {
          "pads": 1
        },
        0
      ]
    ],
    "lesson": "medium/02_data_structures"
  },
  {
    "id": "readfile",
    "title": "Read in memory",
    "goal": "Read the first line of the in-memory file and print just the word.",
    "starter": "from io import StringIO\nf = StringIO(\"sun\\nmoon\")\nprint(f)",
    "solution": "from io import StringIO\nf = StringIO(\"sun\\nmoon\")\nprint(f.readline().strip())",
    "expected": "sun",
    "hint": "readline() returns one line, including its newline. strip() cleans it up.",
    "advice": "readline() returns one line, including its newline. strip() cleans it up.",
    "lesson": "medium/05_data_analysis_with_pandas"
  },
  {
    "id": "writefile",
    "title": "Write in memory",
    "goal": "Write \"sun\" then \"set\" to the buffer and print its full contents.",
    "starter": "from io import StringIO\nf = StringIO()\n# Write here\nprint(f.getvalue())",
    "solution": "from io import StringIO\nf = StringIO()\nf.write(\"sun\")\nf.write(\"set\")\nprint(f.getvalue())",
    "expected": "sunset",
    "hint": "Call write() on the same buffer twice. getvalue() reads all of it.",
    "advice": "Call write() on the same buffer twice. getvalue() reads all of it.",
    "lesson": "medium/05_data_analysis_with_pandas"
  },
  {
    "id": "box",
    "title": "Your first class",
    "goal": "Define a Box class that stores Box(n).size as n and print Box(4).size.",
    "starter": "class Box:\n    def __init__(self, n):\n        pass\n\nprint(Box(4).size)",
    "solution": "class Box:\n    def __init__(self, n):\n        self.size = n\n\nprint(Box(4).size)",
    "expected": "4",
    "hint": "Assign n to self.size so each box remembers its own size.",
    "advice": "Assign n to self.size so each box remembers its own size.",
    "tests": [
      [
        "Box",
        9,
        9
      ],
      [
        "Box",
        0,
        0
      ]
    ],
    "lesson": "medium/03_classes_and_oop"
  },
  {
    "id": "square",
    "title": "A method for area",
    "goal": "Define Square(side) with an area() method returning side squared. Print Square(3).area().",
    "starter": "class Square:\n    def __init__(self, side):\n        self.side = side\n    def area(self):\n        pass\n\nprint(Square(3).area())",
    "solution": "class Square:\n    def __init__(self, side):\n        self.side = side\n    def area(self):\n        return self.side ** 2\n\nprint(Square(3).area())",
    "expected": "9",
    "hint": "Multiply self.side by itself. In Python ** means power.",
    "advice": "Multiply self.side by itself. In Python ** means power.",
    "tests": [
      [
        "Square",
        5,
        25
      ],
      [
        "Square",
        2,
        4
      ]
    ],
    "lesson": "medium/03_classes_and_oop"
  },
  {
    "id": "visits",
    "title": "Count visits",
    "goal": "Print the total visits across the three days.",
    "starter": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\n# Your calculation here",
    "solution": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\nprint(sum(n for day, n in rows))",
    "expected": "18",
    "hint": "Sum the second value in each row.",
    "advice": "Sum the second value in each row.",
    "rows": [
      [
        "Mon",
        4
      ],
      [
        "Tue",
        8
      ],
      [
        "Wed",
        6
      ]
    ],
    "lesson": "medium/05_data_analysis_with_pandas"
  },
  {
    "id": "mean",
    "title": "Daily average",
    "goal": "Print the average number of visits per day.",
    "starter": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\n# Your calculation here",
    "solution": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\nprint(sum(n for day, n in rows) / len(rows))",
    "expected": "6",
    "hint": "Divide the total by the number of days.",
    "advice": "Divide the total by the number of days.",
    "rows": [
      [
        "Mon",
        4
      ],
      [
        "Tue",
        8
      ],
      [
        "Wed",
        6
      ]
    ],
    "lesson": "medium/05_data_analysis_with_pandas"
  },
  {
    "id": "peak",
    "title": "Find the peak",
    "goal": "Print the day label with the most visits.",
    "starter": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\n# Your calculation here",
    "solution": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\nprint(max(rows, key=lambda row: row[1])[0])",
    "expected": "Tue",
    "hint": "Compare visit counts rather than day names, then print the winning label.",
    "advice": "Compare visit counts rather than day names, then print the winning label.",
    "rows": [
      [
        "Mon",
        4
      ],
      [
        "Tue",
        8
      ],
      [
        "Wed",
        6
      ]
    ],
    "lesson": "medium/05_data_analysis_with_pandas"
  },
  {
    "id": "chart",
    "title": "Draw a bar chart",
    "goal": "Pass the visit counts in day order to chart(values) to draw three bars.",
    "starter": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\nchart([])",
    "solution": "rows = [(\"Mon\", 4), (\"Tue\", 8), (\"Wed\", 6)]\nchart([n for day, n in rows])",
    "expected": "",
    "hint": "Pass one list of numbers to chart(), starting with Monday.",
    "advice": "Pass one list of numbers to chart(), starting with Monday.",
    "rows": [
      [
        "Mon",
        4
      ],
      [
        "Tue",
        8
      ],
      [
        "Wed",
        6
      ]
    ],
    "lesson": "medium/05_data_analysis_with_pandas"
  }
];
