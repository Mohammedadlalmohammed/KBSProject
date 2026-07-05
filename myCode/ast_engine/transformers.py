import ast
import re
from typing import Dict, List, Set, Optional

class ArgReplacer(ast.NodeTransformer):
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
    def __init__(self, lineno_to_actions: Dict[int, List[str]]):
        self.actions_map = lineno_to_actions

    def _flatten_nested_ifs(self, statements: List[ast.stmt]) -> List[ast.stmt]:
        guard_clauses = []
        inner_body = statements
        while (
            len(inner_body) > 0
            and isinstance(inner_body[0], ast.If)
            and not inner_body[0].orelse
        ):
            if_node = inner_body[0]
            # Invert condition: if not (condition) -> return
            inverted_test = ast.UnaryOp(op=ast.Not(), operand=if_node.test)
            guard = ast.If(test=inverted_test, body=[ast.Return(value=None)], orelse=[])
            guard_clauses.append(guard)
            inner_body = if_node.body
        return guard_clauses + inner_body

    def _to_snake_case(self, name: str) -> str:
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> Optional[ast.FunctionDef]:
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])
        
        # 1. Handle Node Removal (EmptyFunction, DeadCode)
        if "REMOVE_NODE" in actions:
            return None

        # Process children
        self.generic_visit(node)

        # 2. Add Docstring
        if "ADD_DOCSTRING" in actions:
            if not ast.get_docstring(node):
                doc_node = ast.Expr(value=ast.Constant(value="Auto-generated docstring"))
                node.body.insert(0, doc_node)
        
        # 3. Rename Non-Snake_Case Function
        if "SNAKE_CASE_RENAME" in actions:
            node.name = self._to_snake_case(node.name)

        # 4. Fix Mutable Defaults
        if "FIX_MUTABLE_DEFAULTS" in actions:
            for i, default in enumerate(node.args.defaults):
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    node.args.defaults[i] = ast.Constant(value=None)
        
        # 5. Compress Args (Too Many Args)
        if "COMPRESS_ARGS" in actions:
            old_arg_names = {a.arg for a in node.args.args if a.arg not in ["self", "cls"]}
            if old_arg_names:
                replacer = ArgReplacer(old_arg_names)
                node.body = [replacer.visit(stmt) for stmt in node.body]
                # Preserve self/cls
                new_args = [a for a in node.args.args if a.arg in ["self", "cls"]]
                new_args.append(ast.arg(arg="dto_request"))
                node.args.args = new_args
                # We simply clear defaults to avoid signature mismatch
                node.args.defaults = []
        
        # 6. Apply Guard Clauses
        if "APPLY_GUARD_CLAUSES" in actions:
            node.body = self._flatten_nested_ifs(node.body)

        return node

    def visit_ClassDef(self, node: ast.ClassDef) -> Optional[ast.ClassDef]:
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])
        
        self.generic_visit(node)

        if "ADD_DOCSTRING" in actions:
            if not ast.get_docstring(node):
                doc_node = ast.Expr(value=ast.Constant(value="Auto-generated docstring"))
                node.body.insert(0, doc_node)
        return node

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.ExceptHandler:
        self.generic_visit(node)
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])
        
        if "FIX_BARE_EXCEPT" in actions and node.type is None:
            node.type = ast.Name(id="Exception", ctx=ast.Load())
            node.name = "e"
        return node

    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        self.generic_visit(node)
        lineno = getattr(node, "lineno", -1)
        actions = self.actions_map.get(lineno, [])
        
        # FIX_EXPLICIT_BOOL_COMPARE: Convert `x == True` to `x`
        if "FIX_EXPLICIT_BOOL_COMPARE" in actions:
            if isinstance(node.ops[0], ast.Eq) and isinstance(node.comparators[0], ast.Constant) and node.comparators[0].value is True:
                # Return the left side of the comparison directly
                return node.left
            if isinstance(node.ops[0], ast.Eq) and isinstance(node.comparators[0], ast.Constant) and node.comparators[0].value is False:
                # Return `not x`
                return ast.UnaryOp(op=ast.Not(), operand=node.left)
        return node
