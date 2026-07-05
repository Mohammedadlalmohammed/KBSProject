import ast
import re
from typing import Any, Dict, List, Set, Tuple

# ─── ثوابت ─────────────────────────────────────────────────────
BUILTIN_NAMES: Set[str] = {
    "list",
    "dict",
    "str",
    "int",
    "set",
    "tuple",
    "float",
    "bool",
    "id",
    "type",
    "dir",
    "len",
    "range",
    "print",
    "input",
    "open",
    "map",
    "filter",
    "zip",
    "sum",
    "min",
    "max",
    "abs",
    "round",
    "sorted",
    "reversed",
    "enumerate",
    "hash",
    "hex",
    "oct",
    "bin",
    "format",
    "repr",
    "object",
    "super",
    "property",
    "staticmethod",
    "classmethod",
    "isinstance",
    "issubclass",
    "callable",
    "iter",
    "next",
    "bytes",
    "bytearray",
    "memoryview",
    "complex",
    "frozenset",
}
MEANINGLESS_NAMES: Set[str] = {
    "temp",
    "tmp",
    "data",
    "info",
    "stuff",
    "var",
    "obj",
    "val",
    "foo",
    "bar",
    "baz",
    "qux",
    "thing",
    "item",
    "result",
    "res",
    "ret",
    "value",
    "output",
    "out",
    "inp",
    "x1",
    "x2",
}
HUNGARIAN_PREFIXES: Tuple[str, ...] = (
    "str_",
    "int_",
    "lst_",
    "list_",
    "dict_",
    "set_",
    "tpl_",
    "b_",
    "f_",
    "n_",
    "s_",
    "arr_",
    "obj_",
)
SECRET_KEYWORDS: Tuple[str, ...] = (
    "password",
    "passwd",
    "secret",
    "token",
    "api_key",
    "apikey",
    "auth_key",
    "access_key",
    "private_key",
    "credential",
)
CONCERN_KEYWORDS: Tuple[str, ...] = (
    "validate",
    "save",
    "send",
    "email",
    "update",
    "archive",
    "notify",
    "create",
    "process",
    "delete",
    "log",
    "cache",
    "parse",
    "render",
    "fetch",
)
# القيم العددية المسموح بها (ليست أرقاماً سحرية)
ALLOWED_MAGIC_VALUES: Set[object] = {0, 1, -1, 2, 0.0, 1.0, 100, True, False}


class ASTFactExtractor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.facts_list: List[Dict[str, Any]] = []
        self.registry: Dict[int, ast.AST] = {}

    # ─── مساعدات داخلية ─────────────────────────────────────────
    def _add_fact(
        self, node: ast.AST, node_type: str, name: str, **kwargs: Any
    ) -> None:
        """_summary_

        Args:
            node (ast.AST): _description_
            node_type (str): _description_
            name (str): _description_
        """
        n_id = id(node)
        self.registry[n_id] = node
        fact: Dict[str, Any] = {
            "node_id": n_id,
            "node_type": node_type,
            "func_name": name,  # للتوافق مع القواعد القديمة
            "name": name,
            **kwargs,
        }
        self.facts_list.append(fact)

    def _get_nesting_depth(self, node: ast.AST, current_depth: int = 0) -> int:
        max_depth = current_depth
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                depth = self._get_nesting_depth(child, current_depth + 1)
                max_depth = max(max_depth, depth)
            else:
                max_depth = max(
                    max_depth, self._get_nesting_depth(child, current_depth)
                )
        return max_depth

    def _count_bool_operators(self, node: ast.AST) -> int:
        count = 0
        for child in ast.walk(node):
            if isinstance(child, ast.BoolOp):
                count += len(child.values) - 1
        return count

    # ─── زيارة المستوى الأعلى (Module) ──────────────────────────
    def visit_Module(self, node: ast.Module) -> None:
        # R73: Wildcard Imports
        has_wildcard_imports = any(
            isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names)
            for n in node.body
        )
        # R74: Unused Imports (تقريبي – نبحث عن الأسماء المستوردة التي لا تظهر لاحقاً)
        imported_names: Set[str] = set()
        for n in node.body:
            if isinstance(n, ast.Import):
                for alias in n.names:
                    imported_names.add(alias.asname or alias.name.split(".")[0])
            elif isinstance(n, ast.ImportFrom):
                for alias in n.names:
                    if alias.name != "*":
                        imported_names.add(alias.asname or alias.name)
        used_names_in_module: Set[str] = set()
        for child in ast.walk(node):
            if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
                used_names_in_module.add(child.id)
            elif isinstance(child, ast.Attribute):
                if isinstance(child.value, ast.Name):
                    used_names_in_module.add(child.value.id)
        unused_imports = imported_names - used_names_in_module
        has_unused_imports = len(unused_imports) > 0
        # R72: Multiple statements on one line (`;`)
        has_multi_statement_lines = False
        for child in ast.walk(node):
            if hasattr(child, "col_offset") and hasattr(child, "end_col_offset"):
                pass  # سنتحقق عبر source لكن AST لا يدعم `;` مباشرة
        # سنستخدم فحص أبسط: عقدتان في نفس السطر
        line_counts: Dict[int, int] = {}
        for child in ast.iter_child_nodes(node):
            if hasattr(child, "lineno"):
                line_counts[child.lineno] = line_counts.get(child.lineno, 0) + 1
        has_multi_statement_lines = any(c > 1 for c in line_counts.values())
        self._add_fact(
            node,
            "module",
            "global_module",
            has_wildcard_imports=has_wildcard_imports,
            has_unused_imports=has_unused_imports,
            has_multi_statement_lines=has_multi_statement_lines,
        )
        self.generic_visit(node)

    # ─── زيارة تعريف الفئة (Class) ─────────────────────────────
    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        # R5: Non-CamelCase class name
        is_camel_case = bool(re.match(r"^[A-Z][a-zA-Z0-9]*$", node.name))
        # R21: Missing Class Docstring
        has_docstring = ast.get_docstring(node) is not None
        methods = [
            n
            for n in node.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        ]
        public_methods = [m for m in methods if not m.name.startswith("_")]
        # R22: God Class
        is_god_class = len(public_methods) > 15
        # R23: Data-Only Class
        is_data_only = len(methods) < 2
        # R30: Missing __init__
        has_init = any(m.name == "__init__" for m in methods)
        # R28: Mutable Class Attributes
        has_mutable_class_attr = any(
            isinstance(n, ast.Assign)
            and isinstance(n.value, (ast.List, ast.Dict, ast.Set))
            for n in node.body
        )
        # R24/R26: Method Could Be Function / Static Method Missing Decorator
        methods_not_using_self: List[str] = []
        for m in methods:
            if m.name.startswith("__") and m.name.endswith("__"):
                continue
            if not m.args.args:
                continue
            first_arg = m.args.args[0].arg
            if first_arg in ("self", "cls"):
                # تحقق هل يستخدم self/cls فعلاً
                uses_first_arg = any(
                    isinstance(n, ast.Name)
                    and n.id == first_arg
                    and isinstance(n.ctx, ast.Load)
                    for n in ast.walk(m)
                )
                # استثناء: إذا كان يحتوي على decorator مثل @staticmethod
                has_static_decorator = any(
                    (isinstance(d, ast.Name) and d.id == "staticmethod")
                    or (isinstance(d, ast.Attribute) and d.attr == "staticmethod")
                    for d in m.decorator_list
                )
                if not uses_first_arg and not has_static_decorator:
                    methods_not_using_self.append(m.name)
        has_methods_not_using_self = len(methods_not_using_self) > 0
        # R27: Class Variables Shadowing Instance Variables
        class_var_names: Set[str] = set()
        for n in node.body:
            if isinstance(n, ast.Assign):
                for target in n.targets:
                    if isinstance(target, ast.Name):
                        class_var_names.add(target.id)
        instance_var_names: Set[str] = set()
        for m in methods:
            if m.name == "__init__":
                for n in ast.walk(m):
                    if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name):
                        if n.value.id == "self" and isinstance(n.ctx, ast.Store):
                            instance_var_names.add(n.attr)
        has_class_var_shadowing = bool(class_var_names & instance_var_names)
        self._add_fact(
            node,
            "class",
            node.name,
            is_camel_case=is_camel_case,
            has_docstring=has_docstring,
            is_god_class=is_god_class,
            is_data_only=is_data_only,
            has_init=has_init,
            has_mutable_class_attr=has_mutable_class_attr,
            has_methods_not_using_self=has_methods_not_using_self,
            has_class_var_shadowing=has_class_var_shadowing,
            public_methods_count=len(public_methods),
            total_methods_count=len(methods),
        )
        self.generic_visit(node)

    # ─── زيارة تعريف الدالة ─────────────────────────────────────
    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._analyze_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._analyze_function(node)

    def _analyze_function(self, node: ast.AST) -> None:
        name = getattr(node, "name", "unknown")
        args = node.args.args
        # ══════════════════════════════════════════════════════════
        #  مجموعة 1: التسمية (Naming)
        # ══════════════════════════════════════════════════════════
        # R4: Non-Snake_Case function name
        is_snake_case = bool(re.match(r"^[a-z_][a-z0-9_]*$", name)) or name.startswith(
            "__"
        )
        # R9: Consecutive Underscores
        has_consecutive_underscores = "__" in name and not (
            name.startswith("__") and name.endswith("__")
        )
        # ══════════════════════════════════════════════════════════
        #  مجموعة 2: تصميم الدوال (Function Design)
        # ══════════════════════════════════════════════════════════
        # R11: Too Many Arguments
        args_count = len(args)
        # R12: Too Many Returns
        returns = [n for n in ast.walk(node) if isinstance(n, ast.Return)]
        returns_count = len(returns)
        # R13: Function Too Long
        start_line = getattr(node, "lineno", 0)
        end_line = getattr(node, "end_lineno", start_line)
        body_length = end_line - start_line
        # R14: Too Many Local Variables
        local_vars: Set[str] = set()
        for n in ast.walk(node):
            if isinstance(n, ast.Assign):
                for target in n.targets:
                    if isinstance(target, ast.Name):
                        local_vars.add(target.id)
        # R15: Boolean Trap (True/False as positional args in calls)
        has_boolean_trap = False
        for n in ast.walk(node):
            if isinstance(n, ast.Call):
                for arg in n.args:
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, bool):
                        has_boolean_trap = True
                        break
        # R16: Unused Arguments
        used_names: Set[str] = {
            n.id
            for n in ast.walk(node)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
        }
        unused_args = [
            a.arg
            for a in args
            if a.arg not in used_names and a.arg not in ("self", "cls")
        ]
        # R17: Empty Function
        is_empty = (len(node.body) == 1 and isinstance(node.body[0], ast.Pass)) or (
            len(node.body) == 1
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)
        )
        # R18: Missing Docstring
        has_docstring = ast.get_docstring(node) is not None
        # R19 + R20: Missing Type Hints (parameters + return)
        missing_param_hints = any(
            arg.annotation is None for arg in args if arg.arg not in ("self", "cls")
        )
        missing_return_hint = not getattr(node, "returns", None)
        missing_type_hints = missing_param_hints or missing_return_hint
        # ══════════════════════════════════════════════════════════
        #  مجموعة 3: التعقيد والتحكم (Complexity & Control Flow)
        # ══════════════════════════════════════════════════════════
        # R31: Deep Nesting
        nesting_depth = self._get_nesting_depth(node)
        # R32: Else After Return (Guard Clause pattern)
        has_else_after_return = False
        for child in ast.walk(node):
            if isinstance(child, ast.If) and child.orelse:
                # هل الـ if body ينتهي بـ return؟
                if child.body and isinstance(child.body[-1], ast.Return):
                    has_else_after_return = True
        # R34: Unnecessary elif after return
        has_elif_after_return = False
        for child in ast.walk(node):
            if isinstance(child, ast.If) and child.orelse:
                if child.body and isinstance(child.body[-1], ast.Return):
                    if len(child.orelse) == 1 and isinstance(child.orelse[0], ast.If):
                        has_elif_after_return = True
        # R35: Boolean Explicit Comparison (x == True / x == False)
        has_bool_comp = any(
            isinstance(n, ast.Compare)
            and any(
                isinstance(c, ast.Constant) and isinstance(c.value, bool)
                for c in n.comparators
            )
            for n in ast.walk(node)
        )
        # R36: Length Explicit Comparison (len(x) > 0 / len(x) == 0)
        has_len_check = False
        for n in ast.walk(node):
            if isinstance(n, ast.Compare):
                if isinstance(n.left, ast.Call):
                    if isinstance(n.left.func, ast.Name) and n.left.func.id == "len":
                        if any(
                            isinstance(c, ast.Constant) and c.value == 0
                            for c in n.comparators
                        ):
                            has_len_check = True
        # R37: Complex Boolean Logic (> 3 and/or في شرط واحد)
        has_complex_boolean = False
        for child in ast.walk(node):
            if isinstance(child, ast.If):
                if self._count_bool_operators(child.test) > 3:
                    has_complex_boolean = True
                    break
        # R38: Not In Operator (not x in y بدلاً من x not in y)
        has_not_in_antipattern = False
        for n in ast.walk(node):
            if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
                if isinstance(n.operand, ast.Compare):
                    if any(isinstance(op, ast.In) for op in n.operand.ops):
                        has_not_in_antipattern = True
        # R39: Collapsible Nested Ifs
        has_collapsible_ifs = False
        for child in ast.walk(node):
            if isinstance(child, ast.If) and not child.orelse:
                if (
                    len(child.body) == 1
                    and isinstance(child.body[0], ast.If)
                    and not child.body[0].orelse
                ):
                    has_collapsible_ifs = True
        # R40: None Explicit Comparison (x == None بدلاً من x is None)
        has_none_comp = any(
            isinstance(n, ast.Compare)
            and any(
                isinstance(c, ast.Constant) and c.value is None for c in n.comparators
            )
            and any(isinstance(op, (ast.Eq, ast.NotEq)) for op in n.ops)
            for n in ast.walk(node)
        )
        # ══════════════════════════════════════════════════════════
        #  مجموعة 4: معالجة الأخطاء (Exception Handling)
        # ══════════════════════════════════════════════════════════
        # R41: Bare Except
        has_bare_except = any(
            isinstance(h, ast.ExceptHandler) and h.type is None
            for h in ast.walk(node)
            if isinstance(h, ast.ExceptHandler)
        )
        # R42: Broad Exception
        has_broad_except = any(
            isinstance(h, ast.ExceptHandler)
            and isinstance(h.type, ast.Name)
            and h.type.id == "Exception"
            for h in ast.walk(node)
            if isinstance(h, ast.ExceptHandler)
        )
        # R43: Except Pass
        has_except_pass = any(
            isinstance(h, ast.ExceptHandler)
            and len(h.body) == 1
            and isinstance(h.body[0], ast.Pass)
            for h in ast.walk(node)
            if isinstance(h, ast.ExceptHandler)
        )
        # R44: Bloated Try Block (> 10 أسطر)
        has_bloated_try = False
        for n in ast.walk(node):
            if isinstance(n, ast.Try):
                try_start = getattr(n, "lineno", 0)
                try_end = max(
                    (getattr(stmt, "end_lineno", try_start) for stmt in n.body),
                    default=try_start,
                )
                if try_end - try_start > 10:
                    has_bloated_try = True
        # R46: Reraise Without From
        has_reraise_without_from = False
        for n in ast.walk(node):
            if isinstance(n, ast.ExceptHandler):
                for child in ast.walk(n):
                    if (
                        isinstance(child, ast.Raise)
                        and child.exc is not None
                        and child.cause is None
                    ):
                        # raise SomeException(...)  بدون from
                        if isinstance(child.exc, ast.Call):
                            has_reraise_without_from = True
        # R47: Return In Finally
        has_return_in_finally = False
        for n in ast.walk(node):
            if isinstance(n, ast.Try) and n.finalbody:
                for stmt in ast.walk(n):
                    if isinstance(stmt, ast.Return):
                        # تحقق أنه داخل finalbody
                        for fb in n.finalbody:
                            if any(isinstance(s, ast.Return) for s in ast.walk(fb)):
                                has_return_in_finally = True
        # R48: Raising Generic Exception (raise Exception("..."))
        has_generic_raise = False
        for n in ast.walk(node):
            if isinstance(n, ast.Raise) and n.exc is not None:
                if isinstance(n.exc, ast.Call) and isinstance(n.exc.func, ast.Name):
                    if n.exc.func.id == "Exception":
                        has_generic_raise = True
        # ══════════════════════════════════════════════════════════
        #  مجموعة 5: الممارسات البايثونية (Pythonic Idioms)
        # ══════════════════════════════════════════════════════════
        # R51: Range-Len Antipattern
        has_range_len = False
        for n in ast.walk(node):
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id == "range"
            ):
                if n.args and isinstance(n.args[0], ast.Call):
                    if (
                        isinstance(n.args[0].func, ast.Name)
                        and n.args[0].func.id == "len"
                    ):
                        has_range_len = True
        # R52: Mutable Default Arguments
        has_mutable_default = any(
            isinstance(d, (ast.List, ast.Dict, ast.Set))
            for d in node.args.defaults + node.args.kw_defaults
            if d is not None
        )
        # R54: Dict Keys Antipattern (for k in d.keys():)
        has_dict_keys_antipattern = False
        for n in ast.walk(node):
            if isinstance(n, (ast.For, ast.AsyncFor)):
                if isinstance(n.iter, ast.Call) and isinstance(
                    n.iter.func, ast.Attribute
                ):
                    if n.iter.func.attr == "keys" and not n.iter.args:
                        has_dict_keys_antipattern = True
        # R55: String Concatenation In Loop
        has_string_concat_in_loop = False
        for n in ast.walk(node):
            if isinstance(n, (ast.For, ast.While)):
                for child in ast.walk(n):
                    if isinstance(child, ast.AugAssign) and isinstance(
                        child.op, ast.Add
                    ):
                        if isinstance(child.target, ast.Name):
                            has_string_concat_in_loop = True
        # R56: Old String Formatting (% or .format())
        has_old_formatting = False
        for n in ast.walk(node):
            if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mod):
                if isinstance(n.left, ast.Constant) and isinstance(n.left.value, str):
                    has_old_formatting = True
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute):
                if n.func.attr == "format":
                    if isinstance(n.func.value, ast.Constant) and isinstance(
                        n.func.value.value, str
                    ):
                        has_old_formatting = True
        # R57: Type Comparison (type(x) == type(y))
        has_type_comparison = False
        for n in ast.walk(node):
            if isinstance(n, ast.Compare):
                if (
                    isinstance(n.left, ast.Call)
                    and isinstance(n.left.func, ast.Name)
                    and n.left.func.id == "type"
                ):
                    has_type_comparison = True
        # R58: Assigned Lambda
        has_assigned_lambda = False
        for n in ast.walk(node):
            if isinstance(n, ast.Assign):
                if isinstance(n.value, ast.Lambda):
                    has_assigned_lambda = True
        # R59: Duplicate Dict Keys
        has_duplicate_dict_keys = False
        for n in ast.walk(node):
            if isinstance(n, ast.Dict):
                keys = []
                for k in n.keys:
                    if isinstance(k, ast.Constant):
                        keys.append(k.value)
                if len(keys) != len(set(keys)):
                    has_duplicate_dict_keys = True
        # R60: Unnecessary Pass
        has_unnecessary_pass = False
        for n in ast.walk(node):
            if hasattr(n, "body") and isinstance(n.body, list):
                if len(n.body) > 1 and any(isinstance(s, ast.Pass) for s in n.body):
                    has_unnecessary_pass = True
        # R75: Open Without With
        has_open_without_with = False
        # نبحث عن open() في assign (ليس داخل with)
        with_targets: Set[int] = set()
        for n in ast.walk(node):
            if isinstance(n, ast.With):
                for item in n.items:
                    with_targets.add(id(item.context_expr))
        for n in ast.walk(node):
            if (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id == "open"
            ):
                if id(n) not in with_targets:
                    # تحقق هل هو داخل with
                    has_open_without_with = True
        # R79: Float Exact Comparison (x == 3.14)
        has_float_comparison = False
        for n in ast.walk(node):
            if isinstance(n, ast.Compare):
                all_values = [n.left] + list(n.comparators)
                if any(isinstance(op, (ast.Eq, ast.NotEq)) for op in n.ops):
                    if any(
                        isinstance(v, ast.Constant) and isinstance(v.value, float)
                        for v in all_values
                    ):
                        has_float_comparison = True
        # R80: Mixed Yield and Return
        has_yield = any(
            isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(node)
        )
        has_return_value = any(
            isinstance(n, ast.Return) and n.value is not None for n in ast.walk(node)
        )
        has_mixed_yield_return = has_yield and has_return_value
        # ══════════════════════════════════════════════════════════
        #  مجموعة 6: الأمان والنظافة (Security & Smells)
        # ══════════════════════════════════════════════════════════
        # R66: Magic Numbers
        has_magic_numbers = any(
            isinstance(n, ast.Constant)
            and isinstance(n.value, (int, float))
            and n.value not in ALLOWED_MAGIC_VALUES
            for n in ast.walk(node)
        )
        # R68: Eval/Exec Usage
        has_eval_exec = any(
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
            and n.func.id in ("eval", "exec")
            for n in ast.walk(node)
        )
        # R69: Dead Code (code after return/break/continue)
        has_dead_code = False
        for child in ast.walk(node):
            if hasattr(child, "body") and isinstance(child.body, list):
                for i, stmt in enumerate(child.body):
                    if isinstance(stmt, (ast.Return, ast.Break, ast.Continue)):
                        if i < len(child.body) - 1:
                            has_dead_code = True
                            break
        # R70: Print in Production
        has_print = any(
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
            and n.func.id == "print"
            for n in ast.walk(node)
        )
        # R71: Assert in Production
        has_assert = any(isinstance(n, ast.Assert) for n in ast.walk(node))
        # R65: Global Statement
        has_global = any(isinstance(n, ast.Global) for n in ast.walk(node))
        # R64: sys.exit deep
        has_sys_exit = any(
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and isinstance(n.func.value, ast.Name)
            and n.func.value.id == "sys"
            and n.func.attr == "exit"
            for n in ast.walk(node)
        )
        # R29: __init__ returning value
        init_returns_value = False
        if name == "__init__":
            init_returns_value = any(r.value is not None for r in returns)
        # R10: Multiple Responsibilities (concerns count)
        calls = [n for n in ast.walk(node) if isinstance(n, ast.Call)]
        concerns: Set[str] = set()
        for call in calls:
            if isinstance(call.func, ast.Name):
                for kw in CONCERN_KEYWORDS:
                    if kw in call.func.id.lower():
                        concerns.add(kw)
            elif isinstance(call.func, ast.Attribute):
                for kw in CONCERN_KEYWORDS:
                    if kw in call.func.attr.lower():
                        concerns.add(kw)
        concerns_count = len(concerns)
        # R76: Inconsistent Return (بعض المسارات تعيد قيمة وبعضها None)
        has_inconsistent_return = False
        if returns:
            has_value_returns = any(r.value is not None for r in returns)
            has_none_returns = any(r.value is None for r in returns)
            if has_value_returns and has_none_returns:
                has_inconsistent_return = True
        # R77: Unused Local Variables
        assigned_vars: Set[str] = set()
        for n in ast.walk(node):
            if isinstance(n, ast.Assign):
                for target in n.targets:
                    if isinstance(target, ast.Name):
                        assigned_vars.add(target.id)
        unused_local_vars = assigned_vars - used_names - {"_"}
        has_unused_local_vars = len(unused_local_vars) > 0
        # ══════════════════════════════════════════════════════════
        #  تجميع كل الحقائق
        # ══════════════════════════════════════════════════════════
        self._add_fact(
            node,
            "function",
            name,
            # Naming
            is_snake_case=is_snake_case,
            has_consecutive_underscores=has_consecutive_underscores,
            # Function Design
            args_count=args_count,
            returns_count=returns_count,
            body_length=body_length,
            local_vars_count=len(local_vars),
            has_boolean_trap=has_boolean_trap,
            unused_args_count=len(unused_args),
            is_empty=is_empty,
            has_docstring=has_docstring,
            missing_type_hints=missing_type_hints,
            missing_param_hints=missing_param_hints,
            missing_return_hint=missing_return_hint,
            # Complexity & Control Flow
            nesting_depth=nesting_depth,
            has_else_after_return=has_else_after_return,
            has_elif_after_return=has_elif_after_return,
            has_bool_comp=has_bool_comp,
            has_len_check=has_len_check,
            has_complex_boolean=has_complex_boolean,
            has_not_in_antipattern=has_not_in_antipattern,
            has_collapsible_ifs=has_collapsible_ifs,
            has_none_comp=has_none_comp,
            # Exception Handling
            has_bare_except=has_bare_except,
            has_broad_except=has_broad_except,
            has_except_pass=has_except_pass,
            has_bloated_try=has_bloated_try,
            has_reraise_without_from=has_reraise_without_from,
            has_return_in_finally=has_return_in_finally,
            has_generic_raise=has_generic_raise,
            # Pythonic Idioms
            has_range_len=has_range_len,
            has_mutable_default=has_mutable_default,
            has_dict_keys_antipattern=has_dict_keys_antipattern,
            has_string_concat_in_loop=has_string_concat_in_loop,
            has_old_formatting=has_old_formatting,
            has_type_comparison=has_type_comparison,
            has_assigned_lambda=has_assigned_lambda,
            has_duplicate_dict_keys=has_duplicate_dict_keys,
            has_unnecessary_pass=has_unnecessary_pass,
            has_open_without_with=has_open_without_with,
            has_float_comparison=has_float_comparison,
            has_mixed_yield_return=has_mixed_yield_return,
            # Security & Smells
            has_magic_numbers=has_magic_numbers,
            has_eval_exec=has_eval_exec,
            has_dead_code=has_dead_code,
            has_print=has_print,
            has_assert=has_assert,
            has_global=has_global,
            has_sys_exit=has_sys_exit,
            init_returns_value=init_returns_value,
            concerns_count=concerns_count,
            has_inconsistent_return=has_inconsistent_return,
            has_unused_local_vars=has_unused_local_vars,
            # Mutable Default (backward compat)
            has_mutable_defaults=has_mutable_default,
        )
        self.generic_visit(node)

    # ─── زيارة التعيينات (Assignments) ──────────────────────────
    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            if isinstance(target, ast.Name):
                target_name = target.id
                # R67: Hardcoded Secrets
                if any(sec in target_name.lower() for sec in SECRET_KEYWORDS):
                    if isinstance(node.value, ast.Constant) and isinstance(
                        node.value.value, str
                    ):
                        self._add_fact(
                            node,
                            "assignment",
                            target_name,
                            has_hardcoded_secret=True,
                        )
                # R78: Redundant Assignment (سيتم فحصها على مستوى أعلى)
        self.generic_visit(node)

    # ─── زيارة الأسماء المخزنة (Variable Names) ─────────────────
    def visit_Name(self, node: ast.Name) -> None:
        if isinstance(node.ctx, ast.Store):
            name = node.id
            # R1: Misleading Names (shadowing built-ins)
            is_misleading = name in BUILTIN_NAMES
            # R2: Single Letter Variables
            is_single_letter = len(name) == 1 and name not in {
                "i",
                "j",
                "k",
                "x",
                "y",
                "z",
                "n",
                "_",
                "e",
                "f",
            }
            # R3: Meaningless Names
            is_meaningless = name in MEANINGLESS_NAMES
            # R7: Hungarian Notation
            is_hungarian = name.startswith(HUNGARIAN_PREFIXES)
            # R8: Excessively Long Names
            is_too_long = len(name) > 35
            # R10: Shadowing Built-ins
            is_shadowing_builtin = name in BUILTIN_NAMES
            if any(
                [
                    is_misleading,
                    is_single_letter,
                    is_meaningless,
                    is_hungarian,
                    is_too_long,
                ]
            ):
                self._add_fact(
                    node,
                    "variable",
                    name,
                    is_misleading=is_misleading,
                    is_single_letter=is_single_letter,
                    is_meaningless=is_meaningless,
                    is_hungarian=is_hungarian,
                    is_too_long=is_too_long,
                    is_shadowing_builtin=is_shadowing_builtin,
                )
        self.generic_visit(node)
