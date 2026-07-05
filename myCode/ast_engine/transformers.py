import ast
import re
from typing import Dict, List, Set, Optional

class ArgReplacer(ast.NodeTransformer):
    """Replaces Name references to old argument names with dto_request.attr access."""
    def __init__(self, arg_names: Set[str]) -> None:
        self.arg_names = arg_names

    def visit_Name(self, node: ast.Name) -> ast.AST:
        if isinstance(node.ctx, ast.Load) and node.id in self.arg_names:
            return ast.Attribute(
                value=ast.Name(id="dto_request", ctx=ast.Load()),
                attr=node.id,
                ctx=ast.Load(),
            )
        return node


class CleanCodeTransformer(ast.NodeTransformer):
    """AST-based refactorer that applies automated fixes based on a lineno-to-actions map."""

    def __init__(self, lineno_to_actions: Dict[int, List[str]]):
        self.actions_map = lineno_to_actions

    # ─── Helper: Flatten nested ifs into guard clauses ────────
    def _flatten_nested_ifs(self, statements: List[ast.stmt]) -> List[ast.stmt]:
        guard_clauses = []
        inner_body = statements
        while (
            len(inner_body) > 0
            and isinstance(inner_body[0], ast.If)
            and not inner_body[0].orelse
        ):
            if_node = inner_body[0]
            inverted_test = ast.UnaryOp(op=ast.Not(), operand=if_node.test)
            guard = ast.If(test=inverted_test, body=[ast.Return(value=None)], orelse=[])
            guard_clauses.append(guard)
            inner_body = if_node.body
        return guard_clauses + inner_body

    # ─── Helper: Convert CamelCase to snake_case ──────────────
    def _to_snake_case(self, name: str) -> str:
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

    # ═══════════════════════════════════════════════════════════
    #  FunctionDef Refactorings
    # ═══════════════════════════════════════════════════════════
    def visit_FunctionDef(self, node: ast.FunctionDef) -> Optional[ast.FunctionDef]:
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])

        # 1. Remove empty/dead functions entirely
        if "REMOVE_NODE" in actions:
            return None

        # Process children first
        self.generic_visit(node)

        # 2. Add missing docstring
        if "ADD_DOCSTRING" in actions:
            if not ast.get_docstring(node):
                doc_node = ast.Expr(value=ast.Constant(value=f"TODO: Add docstring for {node.name}"))
                node.body.insert(0, doc_node)

        # 3. Rename Non-Snake_Case to snake_case
        if "SNAKE_CASE_RENAME" in actions:
            node.name = self._to_snake_case(node.name)

        # 4. Fix Mutable Defaults ([] -> None, {} -> None)
        if "FIX_MUTABLE_DEFAULTS" in actions:
            for i, default in enumerate(node.args.defaults):
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    node.args.defaults[i] = ast.Constant(value=None)

        # 5. Compress Too Many Args into dto_request
        if "COMPRESS_ARGS" in actions:
            old_arg_names = {a.arg for a in node.args.args if a.arg not in ["self", "cls"]}
            if old_arg_names:
                replacer = ArgReplacer(old_arg_names)
                node.body = [replacer.visit(stmt) for stmt in node.body]
                new_args = [a for a in node.args.args if a.arg in ["self", "cls"]]
                new_args.append(ast.arg(arg="dto_request"))
                node.args.args = new_args
                node.args.defaults = []

        # 6. Apply Guard Clauses (flatten nested ifs)
        if "APPLY_GUARD_CLAUSES" in actions:
            node.body = self._flatten_nested_ifs(node.body)

        return node

    # ═══════════════════════════════════════════════════════════
    #  ClassDef Refactorings
    # ═══════════════════════════════════════════════════════════
    def visit_ClassDef(self, node: ast.ClassDef) -> Optional[ast.ClassDef]:
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])

        self.generic_visit(node)

        # Add missing docstring
        if "ADD_DOCSTRING" in actions:
            if not ast.get_docstring(node):
                doc_node = ast.Expr(value=ast.Constant(value=f"TODO: Add docstring for {node.name}"))
                node.body.insert(0, doc_node)

        return node

    # ═══════════════════════════════════════════════════════════
    #  ExceptHandler Refactorings
    # ═══════════════════════════════════════════════════════════
    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.ExceptHandler:
        self.generic_visit(node)
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])

        # FIX_BARE_EXCEPT: except: -> except Exception as e:
        if "FIX_BARE_EXCEPT" in actions and node.type is None:
            node.type = ast.Name(id="Exception", ctx=ast.Load())
            node.name = "e"

        return node

    # ═══════════════════════════════════════════════════════════
    #  Compare Refactorings
    # ═══════════════════════════════════════════════════════════
    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        self.generic_visit(node)
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])

        # FIX_EXPLICIT_BOOL_COMPARE: x == True -> x, x == False -> not x
        if "FIX_EXPLICIT_BOOL_COMPARE" in actions:
            if len(node.ops) == 1 and len(node.comparators) == 1:
                op = node.ops[0]
                comp = node.comparators[0]
                if isinstance(comp, ast.Constant):
                    if isinstance(op, ast.Eq) and comp.value is True:
                        return node.left
                    if isinstance(op, ast.Eq) and comp.value is False:
                        return ast.UnaryOp(op=ast.Not(), operand=node.left)
                    if isinstance(op, ast.NotEq) and comp.value is True:
                        return ast.UnaryOp(op=ast.Not(), operand=node.left)
                    if isinstance(op, ast.NotEq) and comp.value is False:
                        return node.left

        # FIX_NONE_COMPARE: x == None -> x is None, x != None -> x is not None
        if "FIX_NONE_COMPARE" in actions:
            if len(node.ops) == 1 and len(node.comparators) == 1:
                op = node.ops[0]
                comp = node.comparators[0]
                if isinstance(comp, ast.Constant) and comp.value is None:
                    if isinstance(op, ast.Eq):
                        node.ops = [ast.Is()]
                    elif isinstance(op, ast.NotEq):
                        node.ops = [ast.IsNot()]

        # FIX_LEN_CHECK: len(x) == 0 -> not x, len(x) > 0 -> x
        if "FIX_LEN_CHECK" in actions:
            if len(node.ops) == 1 and len(node.comparators) == 1:
                comp = node.comparators[0]
                if isinstance(node.left, ast.Call) and isinstance(node.left.func, ast.Name) and node.left.func.id == "len":
                    if isinstance(comp, ast.Constant) and comp.value == 0:
                        if node.left.args:
                            target_arg = node.left.args[0]
                            if isinstance(node.ops[0], (ast.Eq, ast.LtE)):
                                return ast.UnaryOp(op=ast.Not(), operand=target_arg)
                            elif isinstance(node.ops[0], (ast.Gt, ast.NotEq)):
                                return target_arg

        return node

    # ═══════════════════════════════════════════════════════════
    #  UnaryOp Refactorings
    # ═══════════════════════════════════════════════════════════
    def visit_UnaryOp(self, node: ast.UnaryOp) -> ast.AST:
        self.generic_visit(node)
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])

        # FIX_NOT_IN: not x in y -> x not in y
        if "FIX_NOT_IN" in actions:
            if isinstance(node.op, ast.Not) and isinstance(node.operand, ast.Compare):
                comp = node.operand
                if len(comp.ops) == 1 and isinstance(comp.ops[0], ast.In):
                    comp.ops = [ast.NotIn()]
                    return comp

        return node

    # ═══════════════════════════════════════════════════════════
    #  For Loop Refactorings
    # ═══════════════════════════════════════════════════════════
    def visit_For(self, node: ast.For) -> ast.For:
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])
        self.generic_visit(node)

        # FIX_DICT_KEYS: for k in d.keys() -> for k in d
        if "FIX_DICT_KEYS" in actions:
            if isinstance(node.iter, ast.Call) and isinstance(node.iter.func, ast.Attribute):
                if node.iter.func.attr == "keys" and not node.iter.args:
                    node.iter = node.iter.func.value

        # FIX_RANGE_LEN: for i in range(len(x)) -> for i, item in enumerate(x)
        if "FIX_RANGE_LEN" in actions:
            if isinstance(node.iter, ast.Call) and isinstance(node.iter.func, ast.Name) and node.iter.func.id == "range":
                if node.iter.args and isinstance(node.iter.args[0], ast.Call):
                    inner_call = node.iter.args[0]
                    if isinstance(inner_call.func, ast.Name) and inner_call.func.id == "len" and inner_call.args:
                        the_list = inner_call.args[0]
                        old_target = node.target
                        node.target = ast.Tuple(
                            elts=[old_target, ast.Name(id="item", ctx=ast.Store())],
                            ctx=ast.Store()
                        )
                        node.iter = ast.Call(
                            func=ast.Name(id="enumerate", ctx=ast.Load()),
                            args=[the_list],
                            keywords=[]
                        )

        return node

    # ═══════════════════════════════════════════════════════════
    #  Pass Removal (Unnecessary Pass)
    # ═══════════════════════════════════════════════════════════
    def visit_Pass(self, node: ast.Pass) -> Optional[ast.Pass]:
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])

        if "REMOVE_UNNECESSARY_PASS" in actions:
            return None

        return node

    # ═══════════════════════════════════════════════════════════
    #  Assign Refactorings (Lambda -> def)
    # ═══════════════════════════════════════════════════════════
    def visit_Assign(self, node: ast.Assign) -> ast.AST:
        self.generic_visit(node)
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])

        # FIX_ASSIGNED_LAMBDA: f = lambda x: x+1 -> def f(x): return x+1
        if "FIX_ASSIGNED_LAMBDA" in actions:
            if isinstance(node.value, ast.Lambda) and len(node.targets) == 1:
                target = node.targets[0]
                if isinstance(target, ast.Name):
                    lam = node.value
                    func_def = ast.FunctionDef(
                        name=target.id,
                        args=lam.args,
                        body=[ast.Return(value=lam.body)],
                        decorator_list=[],
                        returns=None,
                    )
                    return func_def

        return node
