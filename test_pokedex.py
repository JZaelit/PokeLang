import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from pokedex import PokeLangInterpreter


PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))


def run_program(path):
    interp = PokeLangInterpreter()
    buf = io.StringIO()
    with redirect_stdout(buf):
        interp.run_file(path)
    return buf.getvalue().strip().splitlines()


def run_src(src):
    with tempfile.NamedTemporaryFile("w", suffix=".poke", delete=False, encoding="utf-8") as tmp:
        tmp.write(src)
        path = tmp.name
    try:
        return run_program(path)
    finally:
        os.remove(path)


class TestOriginalPrograms(unittest.TestCase):
    def test_hello_world(self):
        self.assertEqual(run_program(os.path.join(PROJECT_ROOT, "hello_world.poke")), ["Hello World"])

    def test_counter(self):
        self.assertEqual(run_program(os.path.join(PROJECT_ROOT, "counter.poke")), ["42"])

    def test_comparison(self):
        self.assertEqual(run_program(os.path.join(PROJECT_ROOT, "comparison.poke")), ["Pikachu is stronger!"])

    def test_level_up(self):
        self.assertEqual(run_program(os.path.join(PROJECT_ROOT, "level_up.poke")), ["Running total from 1 to 10:", "55"])

    def test_fizzbuzz_1_to_100(self):
        out = run_program(os.path.join(PROJECT_ROOT, "fizzbuzz.poke"))
        self.assertEqual(len(out), 100)
        self.assertEqual(out[0], "1")
        self.assertEqual(out[2], "Fizz")
        self.assertEqual(out[4], "Buzz")
        self.assertEqual(out[14], "FizzBuzz")
        self.assertEqual(out[-1], "Buzz")

    def test_type_mismatch_error(self):
        with self.assertRaises(Exception):
            run_src('wild Fire hp appeared!\nhp is level "bad".\n')


class TestFunctions(unittest.TestCase):
    def test_function_file(self):
        out = run_program(os.path.join(PROJECT_ROOT, "functions.poke"))
        self.assertIn("7 squared is: 49", out)
        self.assertIn("Hello, Trainer Red! Welcome to PokeLang!", out)
        self.assertIn("10 squared is: 100", out)

    def test_function_return_value(self):
        src = (
            "Move Double(n) {\n"
            "  wild Fire r appeared!\n"
            "  r is level n Times 2.\n"
            "  send out r.\n"
            "Learned!\n"
            "wild Fire x appeared!\n"
            "x is level Double called with (5).\n"
            "x used Roar!\n"
        )
        self.assertEqual(run_src(src), ["10"])

    def test_function_no_args(self):
        src = (
            "Move SayHi() {\n"
            '  "Hi!" used Roar!\n'
            "Learned!\n"
            "SayHi used on ()!\n"
        )
        self.assertEqual(run_src(src), ["Hi!"])

    def test_function_wrong_arg_count(self):
        src = (
            "Move Add(a, b) {\n"
            "  wild Fire r appeared!\n"
            "  r is level a Plus b.\n"
            "  send out r.\n"
            "Learned!\n"
            "wild Fire x appeared!\n"
            "x is level Add called with (1).\n"
        )
        with self.assertRaises(Exception):
            run_src(src)


class TestArithmetic(unittest.TestCase):
    def test_arithmetic_file(self):
        out = run_program(os.path.join(PROJECT_ROOT, "arithmetic.poke"))
        self.assertIn("HP after taking 35 damage: 65", out)
        self.assertIn("HP doubled (power-up!): 130", out)

    def test_grudge_subtraction(self):
        src = "wild Fire x appeared!\nx is level 20.\nx used Grudge on 7.\nx used Roar!\n"
        self.assertEqual(run_src(src), ["13"])

    def test_double_edge_multiply(self):
        src = "wild Fire x appeared!\nx is level 6.\nx used Double-Edge on 7.\nx used Roar!\n"
        self.assertEqual(run_src(src), ["42"])

    def test_slash_division(self):
        src = "wild Fire x appeared!\nx is level 20.\nx used Slash on 4.\nx used Roar!\n"
        self.assertEqual(run_src(src), ["5"])

    def test_division_by_zero(self):
        src = "wild Fire x appeared!\nx is level 10.\nx used Slash on 0.\n"
        with self.assertRaises(Exception):
            run_src(src)

    def test_inline_plus(self):
        src = "wild Fire r appeared!\nr is level 3 Plus 4.\nr used Roar!\n"
        self.assertEqual(run_src(src), ["7"])

    def test_inline_minus(self):
        src = "wild Fire r appeared!\nr is level 10 Minus 3.\nr used Roar!\n"
        self.assertEqual(run_src(src), ["7"])

    def test_inline_times(self):
        src = "wild Fire r appeared!\nr is level 3 Times 4.\nr used Roar!\n"
        self.assertEqual(run_src(src), ["12"])

    def test_inline_divby(self):
        src = "wild Fire r appeared!\nr is level 10 DivBy 2.\nr used Roar!\n"
        self.assertEqual(run_src(src), ["5"])


class TestElseBlocks(unittest.TestCase):
    def test_else_file(self):
        out = run_program(os.path.join(PROJECT_ROOT, "else_demo.poke"))
        self.assertIn("Score: 72 => Grade: C", out)
        self.assertIn("You passed the exam!", out)

    def test_else_taken(self):
        src = (
            "wild Grass msg appeared!\n"
            "Battle Start! (1 is super effective against 2) {\n"
            '  msg is level "if branch".\n'
            "Run Away!\n"
            "Or else {\n"
            '  msg is level "else branch".\n'
            "Run Away!\n"
            "msg used Roar!\n"
        )
        self.assertEqual(run_src(src), ["else branch"])

    def test_if_taken_not_else(self):
        src = (
            "wild Grass msg appeared!\n"
            "Battle Start! (2 is super effective against 1) {\n"
            '  msg is level "if branch".\n'
            "Run Away!\n"
            "Or else {\n"
            '  msg is level "else branch".\n'
            "Run Away!\n"
            "msg used Roar!\n"
        )
        self.assertEqual(run_src(src), ["if branch"])


class TestStringInterpolation(unittest.TestCase):
    def test_interpolation_file(self):
        out = run_program(os.path.join(PROJECT_ROOT, "interpolation.poke"))
        self.assertIn("Trainer: Ash", out)
        self.assertIn("Record: 8 wins and 2 losses", out)
        self.assertIn("Total battles: 10", out)

    def test_basic_interpolation(self):
        src = 'wild Fire n appeared!\nn is level 42.\n"The answer is {n}!" used Roar!\n'
        self.assertEqual(run_src(src), ["The answer is 42!"])

    def test_multi_var_interpolation(self):
        src = (
            "wild Grass a appeared!\nwild Grass b appeared!\n"
            'a is level "hello".\nb is level "world".\n'
            '"{a} {b}" used Roar!\n'
        )
        self.assertEqual(run_src(src), ["hello world"])


class TestNotOperator(unittest.TestCase):
    def test_not_false_is_true(self):
        src = (
            "wild Electric f appeared!\nf is level false.\n"
            "Battle Start! (not f is exactly true) {\n"
            '  "yes" used Roar!\n'
            "Run Away!\n"
        )
        self.assertEqual(run_src(src), ["yes"])

    def test_not_true_is_false(self):
        src = (
            "wild Electric f appeared!\nf is level true.\n"
            "Battle Start! (not f is exactly true) {\n"
            '  "yes" used Roar!\n'
            "Run Away!\n"
            "Or else {\n"
            '  "no" used Roar!\n'
            "Run Away!\n"
        )
        self.assertEqual(run_src(src), ["no"])


class TestLineNumbers(unittest.TestCase):
    def test_error_includes_line(self):
        src = "wild Fire hp appeared!\nhp is level 10.\nhp is level \"bad\".\n"
        try:
            run_src(src)
            self.fail("Expected error")
        except Exception as e:
            self.assertIn("Line", str(e))

    def test_undefined_var_error(self):
        src = "ghost used Roar!\n"
        with self.assertRaises(Exception):
            run_src(src)


class TestNewConditions(unittest.TestCase):
    def test_at_least(self):
        src = (
            "wild Fire x appeared!\nx is level 10.\n"
            "Battle Start! (x is at least 10) {\n"
            '  "yes" used Roar!\nRun Away!\n'
        )
        self.assertEqual(run_src(src), ["yes"])

    def test_at_most(self):
        src = (
            "wild Fire x appeared!\nx is level 5.\n"
            "Battle Start! (x is at most 5) {\n"
            '  "yes" used Roar!\nRun Away!\n'
        )
        self.assertEqual(run_src(src), ["yes"])

    def test_not_exactly(self):
        src = (
            "wild Fire x appeared!\nx is level 3.\n"
            "Battle Start! (x is not exactly 5) {\n"
            '  "yes" used Roar!\nRun Away!\n'
        )
        self.assertEqual(run_src(src), ["yes"])


if __name__ == "__main__":
    unittest.main()
