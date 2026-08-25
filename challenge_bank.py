"""Generate a large SkillForge challenge bank (~500)."""

from __future__ import annotations

import json
import random
from typing import Any


def _mcq(
    title: str,
    skill: str,
    difficulty: str,
    description: str,
    options: list[str],
    correct: str,
    xp: int,
) -> dict[str, Any]:
    # Keep correct first in generation, then shuffle for variety — but store stable order
    opts = list(options)
    if correct not in opts:
        opts.append(correct)
    return {
        "title": title,
        "skill": skill,
        "difficulty": difficulty,
        "description": description,
        "starter_code": None,
        "solution": None,
        "test_cases": None,
        "xp_reward": xp,
        "options": json.dumps(opts),
        "correct_answer": correct,
        "challenge_type": "mcq",
    }


def _code(
    title: str,
    skill: str,
    difficulty: str,
    description: str,
    fn: str,
    starter: str,
    solution: str,
    tests: list[dict],
    xp: int,
) -> dict[str, Any]:
    return {
        "title": title,
        "skill": skill,
        "difficulty": difficulty,
        "description": description,
        "starter_code": starter,
        "solution": solution,
        "test_cases": json.dumps(tests),
        "xp_reward": xp,
        "options": None,
        "correct_answer": None,
        "challenge_type": "code",
    }


def _xp(diff: str) -> int:
    return {"Easy": 35, "Medium": 55, "Hard": 80}.get(diff, 40)


# ---------------------------------------------------------------------------
# Python CODE generators (real runnable problems)
# ---------------------------------------------------------------------------

def gen_python_code() -> list[dict]:
    out: list[dict] = []

    # 1) Sum multiples of k
    for k in range(2, 22):
        def make_tests(k=k):
            cases = []
            for nums in ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [k, k * 2, k * 3 + 1], list(range(1, 16))):
                expected = sum(n for n in nums if n % k == 0)
                cases.append({"input": [nums], "expected": expected})
            return cases

        out.append(
            _code(
                f"Sum Multiples of {k}",
                "Python",
                "Easy" if k <= 8 else "Medium",
                f"Write `solve(nums)` that returns the sum of numbers divisible by {k}.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                f"def solve(nums):\n    return sum(n for n in nums if n % {k} == 0)",
                make_tests(),
                _xp("Easy" if k <= 8 else "Medium"),
            )
        )

    # 2) Count greater than threshold
    for t in range(0, 30, 2):
        cases = []
        for nums in ([1, 5, 10, 15, 20, 25], [-3, 0, t, t + 1, t + 5], list(range(-5, 20))):
            cases.append({"input": [nums], "expected": sum(1 for n in nums if n > t)})
        out.append(
            _code(
                f"Count Above {t}",
                "Python",
                "Easy",
                f"Write `solve(nums)` that counts how many values are strictly greater than {t}.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                f"def solve(nums):\n    return sum(1 for n in nums if n > {t})",
                cases,
                35,
            )
        )

    # 3) Multiply all by factor
    for f in range(2, 16):
        cases = []
        for nums in ([1, 2, 3], [0, -1, 4], [10, 20]):
            cases.append({"input": [nums], "expected": [n * f for n in nums]})
        out.append(
            _code(
                f"Scale By {f}",
                "Python",
                "Easy",
                f"Write `solve(nums)` that returns a new list with every element multiplied by {f}.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                f"def solve(nums):\n    return [n * {f} for n in nums]",
                cases,
                35,
            )
        )

    # 4) Clamp values
    for lo, hi in [(0, 10), (1, 5), (-5, 5), (0, 100), (10, 20), (-10, 0), (2, 8), (3, 9)]:
        cases = []
        samples = [[-20, 0, 3, 50], [lo - 1, lo, hi, hi + 1], list(range(lo - 3, hi + 4))]
        for nums in samples:
            cases.append(
                {
                    "input": [nums],
                    "expected": [lo if n < lo else hi if n > hi else n for n in nums],
                }
            )
        out.append(
            _code(
                f"Clamp {lo} to {hi}",
                "Python",
                "Medium",
                f"Write `solve(nums)` that clamps each value into [{lo}, {hi}].",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                f"def solve(nums):\n    return [({lo} if n < {lo} else {hi} if n > {hi} else n) for n in nums]",
                cases,
                55,
            )
        )

    # 5) String repeat / transform
    for n in range(2, 12):
        cases = [
            {"input": ["ab"], "expected": "ab" * n},
            {"input": ["x"], "expected": "x" * n},
            {"input": ["Go"], "expected": "Go" * n},
        ]
        out.append(
            _code(
                f"Repeat String ×{n}",
                "Python",
                "Easy",
                f"Write `solve(s)` that returns `s` repeated {n} times.",
                "solve",
                "def solve(s):\n    # your code here\n    pass",
                f"def solve(s):\n    return s * {n}",
                cases,
                30,
            )
        )

    # 6) Keep only strings longer than L
    for L in range(1, 11):
        samples = [
            ["a", "hi", "hello", "world", "ok"],
            ["python", "js", "sql", "css"],
            ["x" * i for i in range(1, 8)],
        ]
        cases = []
        for words in samples:
            cases.append({"input": [words], "expected": [w for w in words if len(w) > L]})
        out.append(
            _code(
                f"Words Longer Than {L}",
                "Python",
                "Easy" if L <= 4 else "Medium",
                f"Write `solve(words)` returning words with length greater than {L}.",
                "solve",
                "def solve(words):\n    # your code here\n    pass",
                f"def solve(words):\n    return [w for w in words if len(w) > {L}]",
                cases,
                40,
            )
        )

    # 7) Running sum / prefix-like: sum first n
    for n in [3, 4, 5, 6, 7, 8, 10, 12]:
        cases = []
        for nums in ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [10, 20, 30, 40, 50], list(range(1, 20))):
            expected = sum(nums[:n]) if len(nums) >= n else sum(nums)
            cases.append({"input": [nums], "expected": expected})
        out.append(
            _code(
                f"Sum First {n}",
                "Python",
                "Easy",
                f"Write `solve(nums)` that returns the sum of the first {n} elements (or all if shorter).",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                f"def solve(nums):\n    return sum(nums[:{n}])",
                cases,
                35,
            )
        )

    # 8) Absolute difference from target
    for target in [0, 5, 10, 7, 3, 12, 15, 20]:
        cases = []
        for nums in ([1, 5, 10], [target, target + 2, target - 3], [-4, 0, 8, 20]):
            cases.append({"input": [nums], "expected": [abs(n - target) for n in nums]})
        out.append(
            _code(
                f"Distance From {target}",
                "Python",
                "Medium",
                f"Write `solve(nums)` returning absolute distance of each value from {target}.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                f"def solve(nums):\n    return [abs(n - {target}) for n in nums]",
                cases,
                50,
            )
        )

    # 9) Digit sum of integers in list? Better: sum of digits of n
    for n in [10, 99, 123, 456, 789, 1001, 2024, 31415, 88, 7, 55, 999]:
        expected = sum(int(d) for d in str(abs(n)))
        out.append(
            _code(
                f"Digit Sum of {n}",
                "Python",
                "Easy" if n < 1000 else "Medium",
                f"Write `solve()` (no args) that returns the sum of digits of {n}.",
                "solve",
                "def solve():\n    # your code here\n    pass",
                f"def solve():\n    return sum(int(d) for d in str(abs({n})))",
                [{"input": [], "expected": expected}],
                40,
            )
        )

    # Wait - digit sum with no args is weird for runner. Better take n as arg.
    # Replace those with proper signature - remove last batch and redo
    out = [c for c in out if not c["title"].startswith("Digit Sum of ")]
    for label, n in enumerate([10, 99, 123, 456, 789, 1001, 2024, 31415, 88, 7, 55, 999, 42, 100, 250, 808], 1):
        expected = sum(int(d) for d in str(abs(n)))
        out.append(
            _code(
                f"Digit Sum #{label}",
                "Python",
                "Easy" if n < 1000 else "Medium",
                f"Write `solve(n)` that returns the sum of digits of n. Example: solve({n}) → {expected}.",
                "solve",
                "def solve(n):\n    # your code here\n    pass",
                "def solve(n):\n    return sum(int(d) for d in str(abs(n)))",
                [
                    {"input": [n], "expected": expected},
                    {"input": [12], "expected": 3},
                    {"input": [100], "expected": 1},
                ],
                40,
            )
        )

    # 10) Is divisible?
    for d in range(2, 18):
        cases = []
        for n in [d, d * 3, d * 3 + 1, 0, d * 10]:
            cases.append({"input": [n], "expected": n % d == 0})
        out.append(
            _code(
                f"Divisible by {d}?",
                "Python",
                "Easy",
                f"Write `solve(n)` that returns True if n is divisible by {d}.",
                "solve",
                "def solve(n):\n    # your code here\n    pass",
                f"def solve(n):\n    return n % {d} == 0",
                cases,
                30,
            )
        )

    # 11) Max of two lists element-wise? Keep simple: second largest unique approach
    # Square each
    for _ in range(8):
        out.append(
            _code(
                f"Square List #{_ + 1}",
                "Python",
                "Easy",
                "Write `solve(nums)` that returns a list of each number squared.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                "def solve(nums):\n    return [n * n for n in nums]",
                [
                    {"input": [[1, 2, 3]], "expected": [1, 4, 9]},
                    {"input": [[-2, 0, 5]], "expected": [4, 0, 25]},
                    {"input": [[10]], "expected": [100]},
                ],
                35,
            )
        )

    # 12) Filter evens / odds variants
    for mode, title, rule, sol in [
        ("even", "Keep Evens", "n % 2 == 0", "return [n for n in nums if n % 2 == 0]"),
        ("odd", "Keep Odds", "n % 2 != 0", "return [n for n in nums if n % 2 != 0]"),
        ("pos", "Keep Positives", "n > 0", "return [n for n in nums if n > 0]"),
        ("neg", "Keep Negatives", "n < 0", "return [n for n in nums if n < 0]"),
        ("nonzero", "Drop Zeros", "n != 0", "return [n for n in nums if n != 0]"),
    ]:
        for i in range(1, 7):
            samples = [
                [1, 2, 3, 4, 0, -1, -2, 8],
                list(range(-i, i + 5)),
                [0, 0, 1, 2, -3],
            ]
            cases = []
            for nums in samples:
                if mode == "even":
                    expected = [n for n in nums if n % 2 == 0]
                elif mode == "odd":
                    expected = [n for n in nums if n % 2 != 0]
                elif mode == "pos":
                    expected = [n for n in nums if n > 0]
                elif mode == "neg":
                    expected = [n for n in nums if n < 0]
                else:
                    expected = [n for n in nums if n != 0]
                cases.append({"input": [nums], "expected": expected})
            out.append(
                _code(
                    f"{title} #{i}",
                    "Python",
                    "Easy",
                    f"Write `solve(nums)` using the rule: keep values where {rule}.",
                    "solve",
                    "def solve(nums):\n    # your code here\n    pass",
                    f"def solve(nums):\n    {sol}",
                    cases,
                    35,
                )
            )

    # 13) Reverse list / string
    for i, sample in enumerate(
        [
            [1, 2, 3, 4],
            ["a", "b", "c"],
            [10, 20],
            list(range(5)),
            [True, False, True],
            [9, 8, 7, 6, 5],
            [100],
            [1, 1, 2, 3, 5, 8],
        ],
        1,
    ):
        out.append(
            _code(
                f"Reverse List #{i}",
                "Python",
                "Easy",
                "Write `solve(items)` that returns the list reversed (new list).",
                "solve",
                "def solve(items):\n    # your code here\n    pass",
                "def solve(items):\n    return items[::-1]",
                [
                    {"input": [sample], "expected": sample[::-1]},
                    {"input": [[1, 2]], "expected": [2, 1]},
                ],
                30,
            )
        )

    for i, s in enumerate(
        ["skillforge", "python", "racecar", "hello", "SQL", "JavaScript", "career", "roadmap"],
        1,
    ):
        out.append(
            _code(
                f"Reverse String #{i}",
                "Python",
                "Easy",
                "Write `solve(s)` that returns the reversed string.",
                "solve",
                "def solve(s):\n    # your code here\n    pass",
                "def solve(s):\n    return s[::-1]",
                [
                    {"input": [s], "expected": s[::-1]},
                    {"input": ["ab"], "expected": "ba"},
                ],
                30,
            )
        )

    # 14) Average floored
    for i in range(1, 11):
        samples = [
            [1, 2, 3, 4, 5],
            [10, 20, 30],
            list(range(i, i + 6)),
        ]
        cases = []
        for nums in samples:
            cases.append({"input": [nums], "expected": sum(nums) // len(nums)})
        out.append(
            _code(
                f"Integer Average #{i}",
                "Python",
                "Medium",
                "Write `solve(nums)` that returns the integer average (floor division) of the list.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                "def solve(nums):\n    return sum(nums) // len(nums)",
                cases,
                50,
            )
        )

    # 15) Join with separator
    for sep in ["-", "_", ":", "/", "|", ".", ",", " "]:
        cases = [
            {"input": [["a", "b", "c"]], "expected": sep.join(["a", "b", "c"])},
            {"input": [["Skill", "Forge"]], "expected": sep.join(["Skill", "Forge"])},
            {"input": [["1", "2", "3", "4"]], "expected": sep.join(["1", "2", "3", "4"])},
        ]
        out.append(
            _code(
                f"Join With '{sep}'",
                "Python",
                "Easy",
                f"Write `solve(parts)` that joins the string list with '{sep}'.",
                "solve",
                "def solve(parts):\n    # your code here\n    pass",
                f"def solve(parts):\n    return {sep!r}.join(parts)",
                cases,
                35,
            )
        )

    # 16) Count character
    for ch in list("aeiouxyz012"):
        cases = []
        for s in ["banana", "skillforge", "python code", "aabbcc", ch * 3 + "qq"]:
            cases.append({"input": [s], "expected": s.count(ch)})
        out.append(
            _code(
                f"Count '{ch}'",
                "Python",
                "Easy",
                f"Write `solve(s)` that counts occurrences of '{ch}'.",
                "solve",
                "def solve(s):\n    # your code here\n    pass",
                f"def solve(s):\n    return s.count({ch!r})",
                cases,
                30,
            )
        )

    # 17) Power
    for p in range(2, 9):
        cases = [{"input": [n], "expected": n**p} for n in [2, 3, 4, 5]]
        out.append(
            _code(
                f"Raise to Power {p}",
                "Python",
                "Easy" if p <= 4 else "Medium",
                f"Write `solve(n)` that returns n ** {p}.",
                "solve",
                "def solve(n):\n    # your code here\n    pass",
                f"def solve(n):\n    return n ** {p}",
                cases,
                35,
            )
        )

    # 18) Min/max index helpers — return max
    for i in range(1, 9):
        samples = [
            [1, 9, 3, 7],
            [-5, -1, -9],
            list(range(i, i + 8)),
        ]
        cases = [{"input": [nums], "expected": max(nums)} for nums in samples]
        out.append(
            _code(
                f"Find Max #{i}",
                "Python",
                "Easy",
                "Write `solve(nums)` that returns the maximum value.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                "def solve(nums):\n    return max(nums)",
                cases,
                30,
            )
        )
        cases = [{"input": [nums], "expected": min(nums)} for nums in samples]
        out.append(
            _code(
                f"Find Min #{i}",
                "Python",
                "Easy",
                "Write `solve(nums)` that returns the minimum value.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                "def solve(nums):\n    return min(nums)",
                cases,
                30,
            )
        )

    # 19) Unique sorted
    for i in range(1, 10):
        samples = [
            [3, 1, 2, 3, 1],
            [5, 5, 5],
            list(range(i, i + 5)) + list(range(i, i + 3)),
        ]
        cases = [{"input": [nums], "expected": sorted(set(nums))} for nums in samples]
        out.append(
            _code(
                f"Unique Sorted #{i}",
                "Python",
                "Medium",
                "Write `solve(nums)` that returns sorted unique values.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                "def solve(nums):\n    return sorted(set(nums))",
                cases,
                55,
            )
        )

    # 20) Palindrome bool
    for i, s in enumerate(
        [
            "racecar",
            "level",
            "python",
            "abba",
            "Skill",
            "noon",
            "forge",
            "1221",
            "abcba",
            "xyz",
        ],
        1,
    ):
        out.append(
            _code(
                f"Is Palindrome #{i}",
                "Python",
                "Medium",
                "Write `solve(s)` that returns True if s equals its reverse.",
                "solve",
                "def solve(s):\n    # your code here\n    pass",
                "def solve(s):\n    return s == s[::-1]",
                [
                    {"input": [s], "expected": s == s[::-1]},
                    {"input": ["aa"], "expected": True},
                    {"input": ["ab"], "expected": False},
                ],
                50,
            )
        )

    # Deduplicate titles if any collide
    return out


# ---------------------------------------------------------------------------
# MCQ banks
# ---------------------------------------------------------------------------

def gen_python_mcq() -> list[dict]:
    out = []
    topics = [
        (
            "What does `len([1,2,3])` return?",
            ["2", "3", "4", "Error"],
            "3",
            "Easy",
        ),
        (
            "Which creates a dictionary?",
            ["[1,2]", "(1,2)", "{'a': 1}", "{1, 2}"],
            "{'a': 1}",
            "Easy",
        ),
        (
            "What is the output of `bool('')`?",
            ["True", "False", "None", "Error"],
            "False",
            "Easy",
        ),
        (
            "Which keyword defines a function?",
            ["func", "def", "function", "lambda only"],
            "def",
            "Easy",
        ),
        (
            "What does `[1,2,3][-1]` return?",
            ["1", "2", "3", "Error"],
            "3",
            "Easy",
        ),
        (
            "Which is a valid list comprehension?",
            ["[x for x in range(3)]", "for x in range(3) yield x", "(x in range(3))", "list x range 3"],
            "[x for x in range(3)]",
            "Easy",
        ),
        (
            "What does `'py' * 2` produce?",
            ["pypy", "py2", "Error", "py py"],
            "pypy",
            "Easy",
        ),
        (
            "Which method adds an item to a list?",
            ["add()", "append()", "push()", "insert_end()"],
            "append()",
            "Easy",
        ),
        (
            "What is `type([])`?",
            ["<class 'tuple'>", "<class 'list'>", "<class 'dict'>", "<class 'set'>"],
            "<class 'list'>",
            "Easy",
        ),
        (
            "Which loop runs a fixed number of times most idiomatically?",
            ["while True", "for i in range(n)", "loop n", "repeat n"],
            "for i in range(n)",
            "Easy",
        ),
        (
            "What does `5 // 2` return?",
            ["2.5", "2", "3", "2.0"],
            "2",
            "Easy",
        ),
        (
            "How do you open a file for reading?",
            ["open('f.txt', 'r')", "read('f.txt')", "file.open('f.txt')", "fopen('f.txt')"],
            "open('f.txt', 'r')",
            "Medium",
        ),
        (
            "What does `{'a':1}.get('b', 0)` return?",
            ["None", "0", "Error", "1"],
            "0",
            "Medium",
        ),
        (
            "Which statement catches exceptions?",
            ["catch", "except", "rescue", "handle"],
            "except",
            "Easy",
        ),
        (
            "What is a correct way to swap a and b?",
            ["a, b = b, a", "swap(a,b)", "a = b; b = a", "a <=> b"],
            "a, b = b, a",
            "Easy",
        ),
        (
            "What does `sorted([3,1,2])` return?",
            ["[1,2,3]", "[3,2,1]", "None", "(1,2,3)"],
            "[1,2,3]",
            "Easy",
        ),
        (
            "Which is immutable?",
            ["list", "dict", "tuple", "set"],
            "tuple",
            "Easy",
        ),
        (
            "What does `enumerate(['a','b'])` produce when listed?",
            ["[(0,'a'),(1,'b')]", "[(1,'a'),(2,'b')]", "['a','b']", "Error"],
            "[(0,'a'),(1,'b')]",
            "Medium",
        ),
        (
            "Which creates a set?",
            ["{}", "set()", "dict()", "[]"],
            "set()",
            "Medium",
        ),
        (
            "What is `__init__` used for?",
            ["Delete object", "Constructor / initializer", "Import module", "Close file"],
            "Constructor / initializer",
            "Medium",
        ),
        (
            "What does `any([0, '', False])` return?",
            ["True", "False", "None", "0"],
            "False",
            "Medium",
        ),
        (
            "What does `all([1, 2, 3])` return?",
            ["True", "False", "6", "Error"],
            "True",
            "Easy",
        ),
        (
            "Which imports math's sqrt?",
            ["import sqrt from math", "from math import sqrt", "include math.sqrt", "using math.sqrt"],
            "from math import sqrt",
            "Easy",
        ),
        (
            "What is the output of `list(range(2,5))`?",
            ["[2,3,4]", "[2,3,4,5]", "[2,5]", "[0,1,2,3,4]"],
            "[2,3,4]",
            "Easy",
        ),
        (
            "Which keyword exits a loop early?",
            ["exit", "break", "stop", "return only"],
            "break",
            "Easy",
        ),
        (
            "What does `'Hello'.lower()` return?",
            ["HELLO", "hello", "Hello", "Error"],
            "hello",
            "Easy",
        ),
        (
            "Which checks membership?",
            ["has", "in", "contains", "inside"],
            "in",
            "Easy",
        ),
        (
            "What is `None`?",
            ["0", "False", "Null-like singleton", "Empty string"],
            "Null-like singleton",
            "Easy",
        ),
        (
            "Which defines a class?",
            ["class Dog:", "defclass Dog", "struct Dog", "object Dog"],
            "class Dog:",
            "Easy",
        ),
        (
            "What does `zip([1,2],[3,4])` list to?",
            ["[(1,3),(2,4)]", "[1,2,3,4]", "[(1,2),(3,4)]", "Error"],
            "[(1,3),(2,4)]",
            "Medium",
        ),
        (
            "F-string example that is valid?",
            ["f'x={x}'", "f'x={x'", "'x={x}'f", "fmt'x={x}'"],
            "f'x={x}'",
            "Easy",
        ),
        (
            "What does `dict(a=1)` equal?",
            ["{'a': 1}", "{a: 1}", "['a',1]", "Error"],
            "{'a': 1}",
            "Easy",
        ),
        (
            "Which removes and returns last list item?",
            ["pop()", "remove()", "delete()", "shift()"],
            "pop()",
            "Easy",
        ),
        (
            "What is `*args` for?",
            ["Keyword-only args", "Variable positional args", "Decorators", "Imports"],
            "Variable positional args",
            "Medium",
        ),
        (
            "What does `isinstance(3, int)` return?",
            ["True", "False", "int", "Error"],
            "True",
            "Easy",
        ),
        (
            "Which module is commonly used for JSON?",
            ["json", "pickle only", "xml", "yaml built-in only"],
            "json",
            "Easy",
        ),
        (
            "What does `[1,2,3][1:3]` return?",
            ["[1,2]", "[2,3]", "[1,2,3]", "[3]"],
            "[2,3]",
            "Easy",
        ),
        (
            "Virtual environments are typically created with?",
            ["python -m venv env", "pip virtual", "npm venv", "flask env"],
            "python -m venv env",
            "Medium",
        ),
        (
            "What is a generator expression example?",
            ["(x for x in range(3))", "[x for x in range(3)]", "{x: x}", "range.gen()"],
            "(x for x in range(3))",
            "Hard",
        ),
        (
            "Decorators are applied with which symbol?",
            ["@", "#", "$", "&"],
            "@",
            "Medium",
        ),
    ]

    for i, (desc, opts, correct, diff) in enumerate(topics, 1):
        out.append(
            _mcq(
                f"Python Concept #{i}",
                "Python",
                diff,
                desc,
                opts,
                correct,
                _xp(diff),
            )
        )

    # Parameterized MCQs
    for n in range(0, 12):
        out.append(
            _mcq(
                f"range({n}) Length",
                "Python",
                "Easy",
                f"What is `len(list(range({n})))`?",
                [str(n), str(n + 1), str(max(0, n - 1)), "Error"],
                str(n),
                30,
            )
        )
    for a, b in [(2, 3), (5, 2), (10, 4), (7, 3), (9, 2), (8, 5), (6, 4), (12, 5)]:
        out.append(
            _mcq(
                f"Modulo {a}%{b}",
                "Python",
                "Easy",
                f"What is `{a} % {b}`?",
                [str(a % b), str(a // b), str(a + b), str(b % a if a else 0)],
                str(a % b),
                30,
            )
        )
    for s, idx in [("python", 0), ("python", 1), ("forge", -1), ("skill", 2), ("code", -2)]:
        out.append(
            _mcq(
                f"Index '{s}'[{idx}]",
                "Python",
                "Easy",
                f"What is `{s!r}[{idx}]`?",
                [s[idx], s[0], s[-1], "Error"],
                s[idx],
                30,
            )
        )

    return out


def gen_sql_mcq() -> list[dict]:
    base = [
        ("Which keyword filters rows?", ["WHERE", "HAVING only", "ORDER", "GROUP"], "WHERE", "Easy"),
        ("Which sorts results?", ["SORT BY", "ORDER BY", "ARRANGE BY", "ALIGN BY"], "ORDER BY", "Easy"),
        ("Which removes duplicate rows?", ["UNIQUE", "DISTINCT", "DIFFERENT", "DEDUP"], "DISTINCT", "Easy"),
        ("Which joins matching rows from both tables?", ["LEFT JOIN", "INNER JOIN", "CROSS JOIN", "FULL ignore"], "INNER JOIN", "Easy"),
        ("Which aggregates a count?", ["TOTAL()", "COUNT()", "SUMCOUNT()", "SIZE()"], "COUNT()", "Easy"),
        ("Which adds a new row?", ["ADD", "INSERT INTO", "APPEND", "PUT"], "INSERT INTO", "Easy"),
        ("Which changes existing rows?", ["UPDATE", "MODIFY", "ALTER ROW", "CHANGE"], "UPDATE", "Easy"),
        ("Which deletes rows?", ["REMOVE", "DELETE", "DROP ROW", "ERASE"], "DELETE", "Easy"),
        ("Which creates a table?", ["MAKE TABLE", "CREATE TABLE", "NEW TABLE", "BUILD TABLE"], "CREATE TABLE", "Easy"),
        ("PRIMARY KEY must be?", ["Nullable duplicates ok", "Unique identifier", "Always text", "Always float"], "Unique identifier", "Easy"),
        ("HAVING filters what?", ["Rows before GROUP BY", "Groups after aggregation", "Indexes", "Views only"], "Groups after aggregation", "Medium"),
        ("Which finds NULL values?", ["= NULL", "IS NULL", "EQUALS NULL", "NULL?"], "IS NULL", "Easy"),
        ("LIMIT 5 does what?", ["Skips 5 rows", "Returns at most 5 rows", "Creates 5 indexes", "Deletes 5 rows"], "Returns at most 5 rows", "Easy"),
        ("AVG(xp) returns?", ["Sum of xp", "Average of xp", "Max xp", "Count xp"], "Average of xp", "Easy"),
        ("FOREIGN KEY enforces?", ["UI theme", "Referential integrity", "Password rules", "CSS"], "Referential integrity", "Medium"),
        ("UNION combines?", ["Columns only", "Result sets vertically", "Indexes", "Triggers"], "Result sets vertically", "Medium"),
        ("Which is a DDL statement?", ["SELECT", "CREATE TABLE", "INSERT", "UPDATE"], "CREATE TABLE", "Medium"),
        ("BETWEEN 1 AND 5 includes?", ["1 and 5", "Only 2,3,4", "Nothing", "Only 1"], "1 and 5", "Easy"),
        ("LIKE 'A%' matches?", ["Ends with A", "Starts with A", "Contains only A", "Length 1"], "Starts with A", "Easy"),
        ("INDEX mainly improves?", ["Disk color", "Read query speed", "HTML render", "Auth"], "Read query speed", "Medium"),
        ("COALESCE(a,b) returns?", ["a+b", "First non-NULL", "Always b", "Always NULL"], "First non-NULL", "Medium"),
        ("GROUP BY is needed when?", ["Selecting aggregates with non-aggregated columns", "Always", "Never with COUNT", "Only with JOIN"], "Selecting aggregates with non-aggregated columns", "Hard"),
        ("CROSS JOIN produces?", ["Cartesian product", "Only matches", "No rows", "Sorted keys"], "Cartesian product", "Hard"),
        ("TRUNCATE vs DELETE?", ["TRUNCATE removes all rows fast / resets identity often", "Same always", "TRUNCATE deletes one row", "DELETE drops table"], "TRUNCATE removes all rows fast / resets identity often", "Hard"),
        ("View is?", ["Stored query", "Physical always-copy table", "CSS file", "Python function"], "Stored query", "Medium"),
        ("Transaction ACID 'A'?", ["Average", "Atomicity", "Array", "Async"], "Atomicity", "Medium"),
        ("SELECT * FROM t WHERE 1=0 returns?", ["All rows", "No rows", "Error", "One row"], "No rows", "Easy"),
        ("Alias keyword?", ["AS", "ALIAS", "NAME", "LABEL"], "AS", "Easy"),
        ("Which counts non-null xp?", ["COUNT(*)", "COUNT(xp)", "SUM(*)", "LEN(xp)"], "COUNT(xp)", "Medium"),
        ("Self join means?", ["Table joined to itself", "Join without ON", "Join three DBs", "Invalid"], "Table joined to itself", "Medium"),
    ]
    out = []
    for i, (desc, opts, correct, diff) in enumerate(base, 1):
        out.append(_mcq(f"SQL Fundamentals #{i}", "SQL", diff, desc, opts, correct, _xp(diff)))

    # Query pick variants
    queries = [
        (
            "Select usernames with xp over 100",
            "SELECT username FROM users WHERE xp > 100;",
            [
                "SELECT username FROM users WHERE xp > 100;",
                "GET username FROM users IF xp > 100;",
                "SELECT username WHERE users.xp > 100;",
                "FIND users.username xp>100;",
            ],
        ),
        (
            "Count all users",
            "SELECT COUNT(*) FROM users;",
            [
                "SELECT COUNT(*) FROM users;",
                "SELECT TOTAL users;",
                "COUNT ALL users;",
                "SELECT SIZE(users);",
            ],
        ),
        (
            "Average XP by career",
            "SELECT career_path, AVG(xp) FROM users GROUP BY career_path;",
            [
                "SELECT career_path, AVG(xp) FROM users GROUP BY career_path;",
                "SELECT AVG(xp) GROUP career_path;",
                "SELECT career_path AVERAGE xp;",
                "AVG xp BY career_path FROM users;",
            ],
        ),
        (
            "Users ordered by XP desc",
            "SELECT * FROM users ORDER BY xp DESC;",
            [
                "SELECT * FROM users ORDER BY xp DESC;",
                "SELECT * FROM users SORT xp DOWN;",
                "SELECT * FROM users ORDER xp HIGH;",
                "SELECT * DESC xp FROM users;",
            ],
        ),
        (
            "Inner join attempts",
            "SELECT u.username, a.score FROM users u INNER JOIN challenge_attempts a ON u.id = a.user_id;",
            [
                "SELECT u.username, a.score FROM users u INNER JOIN challenge_attempts a ON u.id = a.user_id;",
                "SELECT u.username, a.score FROM users u MERGE a;",
                "SELECT username, score JOIN ALL;",
                "SELECT u + a;",
            ],
        ),
    ]
    for i, (desc, correct, opts) in enumerate(queries, 1):
        for variant in range(1, 9):
            out.append(
                _mcq(
                    f"SQL Query Lab {i}.{variant}",
                    "SQL",
                    "Medium" if variant > 3 else "Easy",
                    f"{desc}. Pick the correct SQL.",
                    opts,
                    correct,
                    45 if variant > 3 else 35,
                )
            )

    # WHERE clause drills
    for col, op, val in [
        ("streak", ">", 3),
        ("streak", ">=", 7),
        ("level", "=", 5),
        ("xp", "<", 200),
        ("xp", "<=", 500),
        ("level", "<>", 1),
        ("streak", ">", 0),
        ("xp", ">", 1000),
    ]:
        correct = f"SELECT * FROM users WHERE {col} {op} {val};"
        out.append(
            _mcq(
                f"Filter {col} {op} {val}",
                "SQL",
                "Easy",
                f"Which query returns users with {col} {op} {val}?",
                [
                    correct,
                    f"SELECT * FROM users IF {col} {op} {val};",
                    f"SELECT * FROM users HAVING {col} {op} {val};",
                    f"SELECT * WHERE {col} {op} {val} FROM users;",
                ],
                correct,
                35,
            )
        )

    return out


def gen_js_mcq() -> list[dict]:
    base = [
        ("Which declares a block-scoped variable?", ["var", "let", "def", "dim"], "let", "Easy"),
        ("Strict equality operator?", ["==", "===", "=", "equals"], "===", "Easy"),
        ("Array method to transform items?", ["map", "forEach only", "splice", "pop"], "map", "Easy"),
        ("Array method to keep matching items?", ["filter", "map", "reduce", "findIndex"], "filter", "Easy"),
        ("Which converts JSON string to object?", ["JSON.parse", "JSON.stringify", "JSON.toObject", "parseJSON"], "JSON.parse", "Easy"),
        ("typeof null is?", ["null", "object", "undefined", "number"], "object", "Medium"),
        ("Promise success handler?", [".then", ".catch only", ".done", ".ok"], ".then", "Easy"),
        ("async function returns?", ["Array", "Promise", "Generator always", "String"], "Promise", "Medium"),
        ("Add event listener method?", ["on()", "addEventListener", "listen", "bindEvent"], "addEventListener", "Easy"),
        ("Template literal uses?", ["''", "\"\"", "``", "%%"], "``", "Easy"),
        ("Spread array copy?", ["[...arr]", "arr.copy()", "arr.clone()", "*arr"], "[...arr]", "Medium"),
        ("Default parameter syntax?", ["function f(x=1)", "function f(x:=1)", "function f(x->1)", "function f(default x)"], "function f(x=1)", "Easy"),
        ("Which is falsy?", ["'0'", "[]", "0", "{}"], "0", "Easy"),
        ("Local storage set item?", ["localStorage.setItem", "storage.put", "window.save", "cookie.set"], "localStorage.setItem", "Medium"),
        ("Arrow function this is?", ["Dynamically rebound always", "Lexically scoped", "Always global", "Always undefined in modules only"], "Lexically scoped", "Hard"),
        ("Module export default?", ["export default x", "module x", "exports: x", "default export = x"], "export default x", "Medium"),
        ("NaN === NaN ?", ["true", "false", "Error", "undefined"], "false", "Hard"),
        ("Array.isArray([])?", ["true", "false", "null", "Error"], "true", "Easy"),
        ("Optional chaining operator?", ["?.", "??", "!:", "::"], "?.", "Medium"),
        ("Nullish coalescing?", ["||", "??", "&&", "?:"], "??", "Medium"),
        ("Remove last array element?", ["pop()", "shift()", "slice()", "delete()"], "pop()", "Easy"),
        ("Add to start of array?", ["push", "unshift", "append", "prependArr"], "unshift", "Easy"),
        ("SetTimeout delay unit?", ["seconds", "milliseconds", "frames", "ticks"], "milliseconds", "Easy"),
        ("const object can mutate props?", ["Yes (binding is const)", "Never", "Only in strict", "Only arrays"], "Yes (binding is const)", "Medium"),
        ("Class constructor keyword?", ["init", "constructor", "create", "new"], "constructor", "Easy"),
        ("Destructure array?", ["const [a,b]=arr", "const {a,b}=arr always", "let a,b from arr", "unpack arr"], "const [a,b]=arr", "Easy"),
        ("Prevent default form submit?", ["e.preventDefault()", "e.stop()", "return kill", "form.block()"], "e.preventDefault()", "Medium"),
        ("fetch API returns?", ["JSON directly", "Promise", "XML only", "callback"], "Promise", "Easy"),
        ("Closures capture?", ["Outer scope variables", "Only globals", "Only DOM", "CPU registers"], "Outer scope variables", "Hard"),
        ("=== vs == ?", ["=== coerces types", "== checks type+value", "=== no coercion", "Same always"], "=== no coercion", "Medium"),
    ]
    out = []
    for i, (desc, opts, correct, diff) in enumerate(base, 1):
        out.append(_mcq(f"JavaScript Core #{i}", "JavaScript", diff, desc, opts, correct, _xp(diff)))

    snippets = [
        ("[1,2,3].map(x => x * 2)", "[2,4,6]", ["[2,4,6]", "[1,2,3]", "[1,4,9]", "undefined"], "Easy"),
        ("[1,2,3].filter(x => x > 1)", "[2,3]", ["[2,3]", "[1]", "[1,2,3]", "3"], "Easy"),
        ("[1,2,3].reduce((a,b)=>a+b,0)", "6", ["6", "123", "0", "[1,2,3]"], "Medium"),
        ("'hi'.toUpperCase()", "HI", ["HI", "hi", "Hi", "Error"], "Easy"),
        ("Boolean(0)", "false", ["false", "true", "0", "null"], "Easy"),
        ("[...'ab']", "['a','b']", ["['a','b']", "'ab'", "['ab']", "Error"], "Medium"),
        ("null ?? 'x'", "x", ["x", "null", "undefined", "Error"], "Medium"),
        ("undefined ?? 'x'", "x", ["x", "undefined", "null", "Error"], "Medium"),
        ("0 || 'x'", "x", ["x", "0", "false", "Error"], "Medium"),
        ("2 ** 3", "8", ["8", "6", "9", "5"], "Easy"),
    ]
    for i, (expr, correct, opts, diff) in enumerate(snippets, 1):
        for v in range(1, 6):
            out.append(
                _mcq(
                    f"JS Eval {i}.{v}",
                    "JavaScript",
                    diff,
                    f"What is the result of `{expr}`?",
                    opts,
                    correct,
                    _xp(diff),
                )
            )

    for n in range(1, 16):
        out.append(
            _mcq(
                f"JS Array Length {n}",
                "JavaScript",
                "Easy",
                f"What is `[...Array({n}).keys()].length`?",
                [str(n), str(n + 1), str(n - 1), "undefined"],
                str(n),
                30,
            )
        )

    return out


def gen_htmlcss_mcq() -> list[dict]:
    base = [
        ("Main page heading tag?", ["<h1>", "<header>", "<title>", "<hero>"], "<h1>", "Easy"),
        ("Link tag?", ["<a>", "<link> for pages", "<href>", "<url>"], "<a>", "Easy"),
        ("Image tag?", ["<img>", "<image>", "<pic>", "<media>"], "<img>", "Easy"),
        ("Unordered list?", ["<ul>", "<ol>", "<li>", "<list>"], "<ul>", "Easy"),
        ("Form input element?", ["<input>", "<field>", "<textbox>", "<entry>"], "<input>", "Easy"),
        ("Semantic nav tag?", ["<nav>", "<menu>", "<navbar>", "<section-nav>"], "<nav>", "Easy"),
        ("CSS property for text color?", ["color", "text-color", "font-color", "fg"], "color", "Easy"),
        ("Make flex container?", ["display: flex", "flex: true", "position: flex", "layout: flex"], "display: flex", "Easy"),
        ("Center with flex?", ["justify-content:center; align-items:center", "text-align:middle", "margin:center", "place:center"], "justify-content:center; align-items:center", "Easy"),
        ("Viewport relative width unit?", ["vw", "em", "pt", "cm"], "vw", "Easy"),
        ("Highest specificity among these?", ["#id", ".class", "div", "*"], "#id", "Medium"),
        ("Pseudo-class for hover?", [":hover", "::hover", ".hover", "#hover"], ":hover", "Easy"),
        ("Grid two columns?", ["grid-template-columns: 1fr 1fr", "columns: 2fr", "flex-columns:2", "grid: two"], "grid-template-columns: 1fr 1fr", "Medium"),
        ("Position out of flow?", ["position: absolute", "position: static", "display: block", "float: none"], "position: absolute", "Medium"),
        ("Responsive images often use?", ["max-width: 100%", "width: fixed always", "zoom:1", "image-fit: stretch"], "max-width: 100%", "Easy"),
        ("Box model width includes padding when?", ["box-sizing: border-box", "box-sizing: content-box", "always never", "display:box"], "box-sizing: border-box", "Medium"),
        ("Accessibility alt on images?", ["Required for meaningful images", "Never needed", "Only CSS", "Only PDFs"], "Required for meaningful images", "Easy"),
        ("HTML5 doctype?", ["<!DOCTYPE html>", "<!HTML5>", "<doctype HTML>", "<html5>"], "<!DOCTYPE html>", "Easy"),
        ("External stylesheet?", ['<link rel="stylesheet" href="style.css">', "<css src>", "<style href>", "<script css>"], '<link rel="stylesheet" href="style.css">', "Easy"),
        ("Z-index works with?", ["Positioned elements", "Only static", "Only tables", "Only SVGs"], "Positioned elements", "Medium"),
        ("rem is relative to?", ["Root font size", "Parent always only", "Viewport", "Device dpi only"], "Root font size", "Medium"),
        ("Media query feature?", ["@media (max-width: 600px)", "@screen 600", "@responsive 600", "#media 600"], "@media (max-width: 600px)", "Easy"),
        ("Opacity 0 means?", ["Invisible but may still take space", "Removed from DOM", "Display none", "Deleted"], "Invisible but may still take space", "Medium"),
        ("button inside form default type?", ["submit", "button", "reset", "click"], "submit", "Medium"),
        ("label for attribute ties to?", ["input id", "input class", "form name only", "CSS id"], "input id", "Easy"),
        ("CSS variable syntax?", ["--main: #fff", "$main: #fff", "@main: #fff", "var main #fff"], "--main: #fff", "Medium"),
        ("Use CSS variable?", ["var(--main)", "use(--main)", "css(--main)", "$(--main)"], "var(--main)", "Easy"),
        ("overflow: hidden does?", ["Clips overflowing content", "Adds scroll always", "Expands parent", "Deletes children"], "Clips overflowing content", "Easy"),
        ("inline vs block?", ["inline doesn't force new line", "inline always 100% width", "block can't have margin", "same"], "inline doesn't force new line", "Easy"),
        ("aria-label helps?", ["Screen readers", "SEO only", "CSS only", "Python backend"], "Screen readers", "Medium"),
    ]
    out = []
    for i, (desc, opts, correct, diff) in enumerate(base, 1):
        out.append(_mcq(f"HTML/CSS Core #{i}", "HTML/CSS", diff, desc, opts, correct, _xp(diff)))

    props = [
        ("color", "text color", ["color", "font-color", "text", "fg-color"]),
        ("background-color", "background color", ["background-color", "bg", "fill", "back-color"]),
        ("margin", "outer spacing", ["margin", "padding", "gap-out", "spacing-out"]),
        ("padding", "inner spacing", ["padding", "margin", "inset", "space-in"]),
        ("border-radius", "rounded corners", ["border-radius", "corner", "round", "radius-border"]),
        ("font-size", "text size", ["font-size", "text-size", "size-font", "type-size"]),
        ("font-weight", "text boldness", ["font-weight", "bold-level", "text-weight", "weight"]),
        ("display", "layout mode", ["display", "layout", "show", "view"]),
        ("position", "positioning scheme", ["position", "place", "locate", "anchor"]),
        ("opacity", "transparency", ["opacity", "alpha-only", "transparent", "see-through"]),
        ("gap", "flex/grid spacing", ["gap", "gutter-only", "space-between-prop", "flex-gap-old"]),
        ("justify-content", "main-axis alignment", ["justify-content", "align-main", "content-justify", "flex-justify"]),
        ("align-items", "cross-axis alignment", ["align-items", "items-align", "cross-align", "valign"]),
        ("width", "element width", ["width", "w", "size-x", "horizontal"]),
        ("height", "element height", ["height", "h", "size-y", "vertical"]),
    ]
    for i, (correct, meaning, opts) in enumerate(props, 1):
        for v in range(1, 4):
            out.append(
                _mcq(
                    f"CSS Property {i}.{v}",
                    "HTML/CSS",
                    "Easy",
                    f"Which CSS property controls {meaning}?",
                    opts,
                    correct,
                    30,
                )
            )

    tags = [
        ("<p>", "paragraph"),
        ("<section>", "thematic grouping"),
        ("<article>", "independent content"),
        ("<footer>", "footer content"),
        ("<header>", "introductory content"),
        ("<button>", "clickable button"),
        ("<table>", "tabular data"),
        ("<tr>", "table row"),
        ("<td>", "table cell"),
        ("<thead>", "table head section"),
        ("<strong>", "strong importance"),
        ("<em>", "emphasized text"),
        ("<span>", "inline generic container"),
        ("<div>", "block generic container"),
        ("<form>", "form container"),
    ]
    for i, (correct, meaning) in enumerate(tags, 1):
        wrong = [t for t, _ in tags if t != correct][:3]
        out.append(
            _mcq(
                f"HTML Tag for {meaning.title()}",
                "HTML/CSS",
                "Easy",
                f"Which tag best represents {meaning}?",
                [correct] + wrong,
                correct,
                30,
            )
        )

    return out


def build_challenge_bank(target: int = 500) -> list[dict]:
    rng = random.Random(42)
    bank: list[dict] = []
    bank.extend(gen_python_code())
    bank.extend(gen_python_mcq())
    bank.extend(gen_sql_mcq())
    bank.extend(gen_js_mcq())
    bank.extend(gen_htmlcss_mcq())

    # If still short, top up with more Python code variants
    n = 1
    while len(bank) < target:
        k = 2 + (n % 17)
        nums_a = list(range(n, n + 8))
        expected = sum(x for x in nums_a if x % k == 0)
        bank.append(
            _code(
                f"Bonus Sum Mod {k} #{n}",
                "Python",
                "Easy" if n % 3 else "Medium",
                f"Write `solve(nums)` returning sum of values divisible by {k}.",
                "solve",
                "def solve(nums):\n    # your code here\n    pass",
                f"def solve(nums):\n    return sum(x for x in nums if x % {k} == 0)",
                [
                    {"input": [nums_a], "expected": expected},
                    {"input": [[k, k * 2, 1]], "expected": k + k * 2},
                ],
                40,
            )
        )
        n += 1

    # Trim / shuffle for mixed ordering while keeping deterministic seed
    if len(bank) > target:
        # Prefer keeping a mix: shuffle then take target
        rng.shuffle(bank)
        bank = bank[:target]
    else:
        rng.shuffle(bank)

    # Ensure unique titles
    seen = set()
    unique = []
    for c in bank:
        title = c["title"]
        base = title
        i = 2
        while title in seen:
            title = f"{base} ({i})"
            i += 1
        c = dict(c)
        c["title"] = title
        seen.add(title)
        unique.append(c)

    return unique[:target]


if __name__ == "__main__":
    challenges = build_challenge_bank(500)
    from collections import Counter

    skills = Counter(c["skill"] for c in challenges)
    types = Counter(c["challenge_type"] for c in challenges)
    print(f"Total: {len(challenges)}")
    print("Skills:", dict(skills))
    print("Types:", dict(types))
