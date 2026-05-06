import re
import sys


class PokeRuntimeError(Exception):
    pass


class PokeLangInterpreter:
    def __init__(self):
        self.variables = {}
        self.types = {}
        self.functions = {}
        self._current_line = 0
        self._line_map = []

    def run_file(self, path):
        with open(path, "r", encoding="utf-8") as f:
            raw_lines = f.readlines()
        lines = []
        line_map = []
        for i, raw in enumerate(raw_lines, start=1):
            stripped = raw.strip()
            if stripped and not stripped.startswith("#"):
                lines.append(stripped)
                line_map.append(i)
        self._line_map = line_map
        self._exec_block(lines, 0, len(lines))

    # ---- block execution ----

    def _exec_block(self, lines, start, end):
        i = start
        while i < end:
            line = lines[i]
            if i < len(self._line_map):
                self._current_line = self._line_map[i]
            while_m = re.match(r"^Trainer\s+(\w+)\s+wants to battle!\s*\((.+)\)\s*\{$", line)
            if while_m:
                name = while_m.group(1)
                cond = while_m.group(2).strip()
                bs = i + 1
                be, el = self._find_block_end(lines, bs, end, name)
                while self._eval_condition(cond):
                    rv = self._exec_block_returning(lines, bs, be)
                    if rv is not None:
                        return rv
                i = el + 1
                continue
            if_m = re.match(r"^Battle Start!\s*\((.+)\)\s*\{$", line)
            if if_m:
                cond = if_m.group(1).strip()
                bs = i + 1
                be, el, has_else, es, ee = self._find_if_end(lines, bs, end)
                if self._eval_condition(cond):
                    rv = self._exec_block_returning(lines, bs, be)
                    if rv is not None:
                        return rv
                elif has_else:
                    rv = self._exec_block_returning(lines, es, ee)
                    if rv is not None:
                        return rv
                i = el + 1
                continue
            fd_m = re.match(r"^Move\s+(\w+)\s*\(([^)]*)\)\s*\{$", line)
            if fd_m:
                fname = fd_m.group(1)
                raw_p = fd_m.group(2).strip()
                params = [p.strip() for p in raw_p.split(",")] if raw_p else []
                bs = i + 1
                be, el = self._find_func_end(lines, bs, end)
                self.functions[fname] = (params, lines[bs:be])
                i = el + 1
                continue
            send_m = re.match(r"^send out\s+(.+)\.$", line)
            if send_m:
                i += 1
                continue
            self._exec_statement(line)
            i += 1

    def _exec_block_returning(self, lines, start, end):
        i = start
        while i < end:
            line = lines[i]
            if i < len(self._line_map):
                self._current_line = self._line_map[i]
            while_m = re.match(r"^Trainer\s+(\w+)\s+wants to battle!\s*\((.+)\)\s*\{$", line)
            if while_m:
                name = while_m.group(1)
                cond = while_m.group(2).strip()
                bs = i + 1
                be, el = self._find_block_end(lines, bs, end, name)
                while self._eval_condition(cond):
                    rv = self._exec_block_returning(lines, bs, be)
                    if rv is not None:
                        return rv
                i = el + 1
                continue
            if_m = re.match(r"^Battle Start!\s*\((.+)\)\s*\{$", line)
            if if_m:
                cond = if_m.group(1).strip()
                bs = i + 1
                be, el, has_else, es, ee = self._find_if_end(lines, bs, end)
                if self._eval_condition(cond):
                    rv = self._exec_block_returning(lines, bs, be)
                    if rv is not None:
                        return rv
                elif has_else:
                    rv = self._exec_block_returning(lines, es, ee)
                    if rv is not None:
                        return rv
                i = el + 1
                continue
            fd_m = re.match(r"^Move\s+(\w+)\s*\(([^)]*)\)\s*\{$", line)
            if fd_m:
                fname = fd_m.group(1)
                raw_p = fd_m.group(2).strip()
                params = [p.strip() for p in raw_p.split(",")] if raw_p else []
                bs = i + 1
                be, el = self._find_func_end(lines, bs, end)
                self.functions[fname] = (params, lines[bs:be])
                i = el + 1
                continue
            send_m = re.match(r"^send out\s+(.+)\.$", line)
            if send_m:
                return self._eval_expr(send_m.group(1).strip())
            self._exec_statement(line)
            i += 1
        return None

    # ---- boundary finders ----

    def _is_open(self, line):
        return (re.match(r"^Trainer\s+\w+\s+wants to battle!\s*\(.+\)\s*\{$", line) or
                re.match(r"^Battle Start!\s*\(.+\)\s*\{$", line) or
                re.match(r"^Move\s+\w+\s*\([^)]*\)\s*\{$", line))

    def _is_close(self, line):
        return (re.match(r"^\w+\s+fainted!$", line) or
                line == "Run Away!" or line == "Learned!")

    def _find_block_end(self, lines, start, end, trainer_name):
        depth = 1
        i = start
        while i < end:
            line = lines[i]
            if self._is_open(line):
                depth += 1
            elif self._is_close(line):
                depth -= 1
                if depth == 0:
                    if not re.match(rf"^{trainer_name}\s+fainted!$", line):
                        raise PokeRuntimeError(
                            f"Line {self._current_line}: Expected '{trainer_name} fainted!' but got '{line}'")
                    return i, i
            i += 1
        raise PokeRuntimeError(f"Missing '{trainer_name} fainted!'")

    def _find_if_end(self, lines, start, end):
        depth = 1
        i = start
        while i < end:
            line = lines[i]
            if self._is_open(line) or line == "Or else {":
                depth += 1
            elif self._is_close(line):
                depth -= 1
                if depth == 0:
                    if line != "Run Away!":
                        raise PokeRuntimeError(
                            f"Line {self._current_line}: Expected 'Run Away!' but got '{line}'")
                    block_end = i
                    if i + 1 < end and lines[i + 1] == "Or else {":
                        es = i + 2
                        j = es
                        ed = 1
                        while j < end:
                            el = lines[j]
                            if self._is_open(el) or el == "Or else {":
                                ed += 1
                            elif self._is_close(el):
                                ed -= 1
                                if ed == 0:
                                    if el != "Run Away!":
                                        raise PokeRuntimeError(
                                            f"Line {self._current_line}: Expected 'Run Away!' to close Or else")
                                    return block_end, j, True, es, j
                            j += 1
                        raise PokeRuntimeError("Missing 'Run Away!' for Or else")
                    return block_end, i, False, -1, -1
            i += 1
        raise PokeRuntimeError("Missing 'Run Away!'")

    def _find_func_end(self, lines, start, end):
        depth = 1
        i = start
        while i < end:
            line = lines[i]
            if self._is_open(line):
                depth += 1
            elif self._is_close(line):
                depth -= 1
                if depth == 0:
                    if line != "Learned!":
                        raise PokeRuntimeError(
                            f"Line {self._current_line}: Expected 'Learned!' but got '{line}'")
                    return i, i
            i += 1
        raise PokeRuntimeError("Missing 'Learned!'")

    # ---- statements ----

    def _exec_statement(self, line):
        # Declaration
        m = re.match(r"^wild\s+(Fire|Grass|Electric|Water)\s+(\w+)\s+appeared!$", line)
        if m:
            vtype, name = m.groups()
            if name in self.variables:
                raise PokeRuntimeError(f"Line {self._current_line}: Variable '{name}' already exists")
            self.types[name] = vtype
            self.variables[name] = 0 if vtype in ("Fire", "Water") else ("" if vtype == "Grass" else False)
            return
        # Assignment
        m = re.match(r"^(\w+)\s+is level\s+(.+)\.$", line)
        if m:
            self._assign(m.group(1), self._eval_expr(m.group(2)))
            return
        # Addition: Helping Hand
        m = re.match(r"^(\w+)\s+used Helping Hand on\s+(.+)\.$", line)
        if m:
            name = m.group(1)
            self._ensure_defined(name)
            self.variables[name] += self._eval_expr(m.group(2))
            return
        # Subtraction: Grudge
        m = re.match(r"^(\w+)\s+used Grudge on\s+(.+)\.$", line)
        if m:
            name = m.group(1)
            self._ensure_defined(name)
            self.variables[name] -= self._eval_expr(m.group(2))
            return
        # Multiplication: Double-Edge
        m = re.match(r"^(\w+)\s+used Double-Edge on\s+(.+)\.$", line)
        if m:
            name = m.group(1)
            self._ensure_defined(name)
            self.variables[name] *= self._eval_expr(m.group(2))
            return
        # Division: Slash
        m = re.match(r"^(\w+)\s+used Slash on\s+(.+)\.$", line)
        if m:
            name = m.group(1)
            self._ensure_defined(name)
            v = self._eval_expr(m.group(2))
            if v == 0:
                raise PokeRuntimeError(f"Line {self._current_line}: Division by zero")
            result = self.variables[name] / v
            if isinstance(self.variables[name], int) and isinstance(v, int) and result == int(result):
                result = int(result)
            self.variables[name] = result
            return
        # Print: Roar
        m = re.match(r"^(.+)\s+used Roar!$", line)
        if m:
            val = self._eval_expr(m.group(1).strip())
            print(self._interpolate(val) if isinstance(val, str) else val)
            return
        # Function call: Name used on (args)!
        m = re.match(r"^(\w+)\s+used on\s*\(([^)]*)\)!$", line)
        if m:
            self._call_function(m.group(1), m.group(2).strip())
            return
        raise PokeRuntimeError(f"Line {self._current_line}: Unknown statement: {line}")

    # ---- function calls ----

    def _call_function(self, fname, raw_args):
        if fname not in self.functions:
            raise PokeRuntimeError(f"Line {self._current_line}: Unknown Move '{fname}'")
        params, body = self.functions[fname]
        arg_list = [a.strip() for a in raw_args.split(",")] if raw_args else []
        if len(arg_list) != len(params):
            raise PokeRuntimeError(
                f"Line {self._current_line}: Move '{fname}' expects {len(params)} args, got {len(arg_list)}")
        saved_vars = dict(self.variables)
        saved_types = dict(self.types)
        saved_map = self._line_map
        arg_vals = [self._eval_expr(a) for a in arg_list]
        for p, v in zip(params, arg_vals):
            t = ("Electric" if isinstance(v, bool) else
                 "Water" if isinstance(v, float) else
                 "Fire" if isinstance(v, int) else "Grass")
            self.types[p] = t
            self.variables[p] = v
        self._line_map = list(range(1, len(body) + 1))
        rv = self._exec_block_returning(body, 0, len(body))
        self.variables = saved_vars
        self.types = saved_types
        self._line_map = saved_map
        return rv

    # ---- helpers ----

    def _ensure_defined(self, name):
        if name not in self.variables:
            raise PokeRuntimeError(f"Line {self._current_line}: Undefined variable '{name}'")

    def _assign(self, name, value):
        self._ensure_defined(name)
        vtype = self.types[name]
        if vtype == "Fire" and not isinstance(value, int):
            raise PokeRuntimeError(f"Line {self._current_line}: Type mismatch: '{name}' expects Fire (Int)")
        if vtype == "Water" and not isinstance(value, (int, float)):
            raise PokeRuntimeError(f"Line {self._current_line}: Type mismatch: '{name}' expects Water (Float)")
        if vtype == "Grass" and not isinstance(value, str):
            raise PokeRuntimeError(f"Line {self._current_line}: Type mismatch: '{name}' expects Grass (String)")
        if vtype == "Electric" and not isinstance(value, bool):
            raise PokeRuntimeError(f"Line {self._current_line}: Type mismatch: '{name}' expects Electric (Bool)")
        self.variables[name] = value

    def _interpolate(self, s):
        def replacer(m):
            vname = m.group(1)
            return str(self.variables[vname]) if vname in self.variables else m.group(0)
        return re.sub(r"\{(\w+)\}", replacer, s)

    # ---- expression evaluation ----

    def _eval_expr(self, expr):
        expr = expr.strip()
        if expr.startswith("(") and expr.endswith(")"):
            return self._eval_expr(expr[1:-1].strip())
        if expr.startswith('"') and expr.endswith('"'):
            return self._interpolate(expr[1:-1])
        if expr == "true": return True
        if expr == "false": return False
        if re.fullmatch(r"-?\d+\.\d+", expr): return float(expr)
        if re.fullmatch(r"-?\d+", expr): return int(expr)
        for op, sym in [(" Confusion ", "%"), (" Plus ", "+"), (" Minus ", "-"),
                        (" Times ", "*"), (" DivBy ", "/")]:
            if op in expr:
                left, right = expr.split(op, 1)
                lv, rv = self._eval_expr(left), self._eval_expr(right)
                if sym == "%" : return lv % rv
                if sym == "+" : return lv + rv
                if sym == "-" : return lv - rv
                if sym == "*" : return lv * rv
                if sym == "/":
                    if rv == 0: raise PokeRuntimeError(f"Line {self._current_line}: Division by zero")
                    result = lv / rv
                    if isinstance(lv, int) and isinstance(rv, int) and result == int(result):
                        return int(result)
                    return result
        m = re.match(r"^(\w+)\s+called with\s*\(([^)]*)\)$", expr)
        if m:
            rv = self._call_function(m.group(1), m.group(2).strip())
            if rv is None:
                raise PokeRuntimeError(f"Line {self._current_line}: Move '{m.group(1)}' has no return value")
            return rv
        if re.fullmatch(r"\w+", expr):
            if expr in self.variables: return self.variables[expr]
            raise PokeRuntimeError(f"Line {self._current_line}: Undefined variable '{expr}'")
        raise PokeRuntimeError(f"Line {self._current_line}: Cannot evaluate: '{expr}'")

    # ---- condition evaluation ----

    def _eval_condition(self, cond):
        cond = cond.strip()
        if cond.startswith("not "):
            return not self._eval_condition(cond[4:].strip())
        if " and " in cond:
            return all(self._eval_condition(p) for p in cond.split(" and "))
        if " or " in cond:
            return any(self._eval_condition(p) for p in cond.split(" or "))
        if cond.startswith("(") and cond.endswith(")"):
            return self._eval_condition(cond[1:-1].strip())
        for pattern, op in [
            (r"^(.+)\s+is super effective against\s+(.+)$", ">"),
            (r"^(.+)\s+is not very effective against\s+(.+)$", "<"),
            (r"^(.+)\s+is exactly\s+(.+)$", "=="),
            (r"^(.+)\s+is at least\s+(.+)$", ">="),
            (r"^(.+)\s+is at most\s+(.+)$", "<="),
            (r"^(.+)\s+is not exactly\s+(.+)$", "!="),
        ]:
            m = re.match(pattern, cond)
            if m:
                lv = self._eval_expr(m.group(1).strip())
                rv = self._eval_expr(m.group(2).strip())
                if op == ">":  return lv > rv
                if op == "<":  return lv < rv
                if op == "==": return lv == rv
                if op == ">=": return lv >= rv
                if op == "<=": return lv <= rv
                if op == "!=": return lv != rv
        raise PokeRuntimeError(f"Line {self._current_line}: Invalid condition: '{cond}'")


def main():
    if len(sys.argv) != 2:
        print("Usage: python pokedex.py <file.poke>")
        sys.exit(1)
    path = sys.argv[1]
    if not path.endswith(".poke"):
        print("Error: Input file must have .poke extension")
        sys.exit(1)
    try:
        PokeLangInterpreter().run_file(path)
    except PokeRuntimeError as e:
        print(f"PokeLang Error: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: File '{path}' not found")
        sys.exit(1)


if __name__ == "__main__":
    main()
 Error: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print(f"Error: File '{path}' not found")
        sys.exit(1)


if __name__ == "__main__":
    main()
