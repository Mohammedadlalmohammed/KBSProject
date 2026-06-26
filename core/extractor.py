import ast
import builtins
import re
from typing import Any, Dict, List, Set


class ASTFactExtractor(ast.NodeVisitor):
    """
    يقوم بزيارة شجرة الكود (AST) لاستخراج الخصائص (Facts)
    لأكثر من 80 تقنية من تقنيات Clean Code.
    """

    def __init__(self) -> None:
        self.facts_list: List[Dict[str, Any]] = []
        self.registry: Dict[int, ast.AST] = {}

    def _add_fact(self, node: ast.AST, node_type: str, name: str, **kwargs) -> None:
        n_id = id(node)
        self.registry[n_id] = node
        fact = {
            "node_id": n_id,
            "node_type": node_type,
            "func_name": name,  # Keeping func_name for backward compatibility with old rules
            "name": name,
            **kwargs
        }
        self.facts_list.append(fact)

    def _get_nesting_depth(self, node: ast.AST, current_depth: int = 0) -> int:
        max_depth = current_depth
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                depth = self._get_nesting_depth(child, current_depth + 1)
                max_depth = max(max_depth, depth)
            else:
                max_depth = max(max_depth, self._get_nesting_depth(child, current_depth))
        return max_depth

    def visit_Module(self, node: ast.Module) -> None:
        has_wildcard = any(
            isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names)
            for n in node.body
        )
        self._add_fact(node, "module", "global_module", has_wildcard_imports=has_wildcard)
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        has_docstring = ast.get_docstring(node) is not None
        methods = [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        public_methods = [m for m in methods if not m.name.startswith("_")]
        
        is_god_class = len(public_methods) > 15
        is_data_only = len(methods) < 2
        
        has_init = any(m.name == "__init__" for m in methods)
        
        # Check class variables vs instance variables (shadowing)
        has_mutable_class_attr = any(
            isinstance(n.value, (ast.List, ast.Dict, ast.Set)) 
            for n in node.body if isinstance(n, ast.Assign)
        )
        
        self._add_fact(node, "class", node.name,
                       has_docstring=has_docstring,
                       is_god_class=is_god_class,
                       is_data_only=is_data_only,
                       has_init=has_init,
                       has_mutable_class_attr=has_mutable_class_attr)
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._analyze_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._analyze_function(node)

    def _analyze_function(self, node: ast.AST) -> None:
        name = getattr(node, "name", "unknown")
        
        # 1. Naming
        is_snake_case = bool(re.match(r'^[a-z_][a-z0-9_]*$', name))
        has_consecutive_underscores = '__' in name and not name.startswith('__')
        
        # 2. Function Design
        args = node.args.args
        args_count = len(args)
        returns = [n for n in ast.walk(node) if isinstance(n, ast.Return)]
        returns_count = len(returns)
        
        start_line = getattr(node, "lineno", 0)
        end_line = getattr(node, "end_lineno", start_line)
        body_length = end_line - start_line
        
        local_vars = {n.targets[0].id for n in ast.walk(node) if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
        
        is_empty = len(node.body) == 1 and isinstance(node.body[0], ast.Pass)
        has_docstring = ast.get_docstring(node) is not None
        missing_type_hints = not getattr(node, "returns", None) or any(arg.annotation is None for arg in args if arg.arg not in ('self', 'cls'))
        
        has_mutable_default = any(isinstance(d, (ast.List, ast.Dict, ast.Set)) for d in node.args.defaults)
        
        # Complexity
        nesting_depth = self._get_nesting_depth(node)
        
        # Smells
        has_magic = any(
            isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and n.value not in [0, 1, 2, -1, 100]
            for n in ast.walk(node)
        )
        
        has_bare_except = any(isinstance(h, ast.ExceptHandler) and h.type is None for h in ast.walk(node))
        has_broad_except = any(isinstance(h, ast.ExceptHandler) and isinstance(h.type, ast.Name) and h.type.id == 'Exception' for h in ast.walk(node))
        has_except_pass = any(isinstance(h, ast.ExceptHandler) and len(h.body) == 1 and isinstance(h.body[0], ast.Pass) for h in ast.walk(node))
        
        has_print = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "print" for n in ast.walk(node))
        has_eval_exec = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("eval", "exec") for n in ast.walk(node))
        
        has_assert = any(isinstance(n, ast.Assert) for n in ast.walk(node))
        has_global = any(isinstance(n, ast.Global) for n in ast.walk(node))
        
        # Init specific
        if name == "__init__":
            init_returns_value = any(r.value is not None for r in returns)
        else:
            init_returns_value = False
            
        # Unused arguments
        used_names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
        unused_args = [a.arg for a in args if a.arg not in used_names and a.arg not in ('self', 'cls')]
        
        # Boolean explicit comp (x == True)
        has_bool_comp = any(
            isinstance(n, ast.Compare) and any(isinstance(c, ast.Constant) and isinstance(c.value, bool) for c in n.comparators)
            for n in ast.walk(node)
        )
        
        # None explicit comp (x == None)
        has_none_comp = any(
            isinstance(n, ast.Compare) and any(isinstance(c, ast.Constant) and c.value is None for c in n.comparators)
            and any(isinstance(op, (ast.Eq, ast.NotEq)) for op in n.ops)
            for n in ast.walk(node)
        )
        
        # Dead code check (already handled by older rules but we can provide the flag)
        # Using a simple check if there's any stmt after return/break/continue in a block
        has_dead_code = False
        for child in ast.walk(node):
            if hasattr(child, 'body') and isinstance(child.body, list):
                for i, stmt in enumerate(child.body):
                    if isinstance(stmt, (ast.Return, ast.Break, ast.Continue)) and i < len(child.body) - 1:
                        has_dead_code = True
                        break

        self._add_fact(node, "function", name,
            is_snake_case=is_snake_case,
            has_consecutive_underscores=has_consecutive_underscores,
            args_count=args_count,
            returns_count=returns_count,
            body_length=body_length,
            local_vars_count=len(local_vars),
            is_empty=is_empty,
            has_docstring=has_docstring,
            missing_type_hints=missing_type_hints,
            has_mutable_default=has_mutable_default,
            nesting_depth=nesting_depth,
            has_magic_numbers=has_magic,
            has_bare_except=has_bare_except,
            has_broad_except=has_broad_except,
            has_except_pass=has_except_pass,
            has_print=has_print,
            has_eval_exec=has_eval_exec,
            has_assert=has_assert,
            has_global=has_global,
            init_returns_value=init_returns_value,
            unused_args_count=len(unused_args),
            has_bool_comp=has_bool_comp,
            has_none_comp=has_none_comp,
            has_dead_code=has_dead_code
        )
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            if isinstance(target, ast.Name):
                name = target.id.lower()
                if any(sec in name for sec in ["password", "secret", "token", "api_key"]):
                    if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                        self._add_fact(node, "assignment", target.id, has_hardcoded_secret=True)
        self.generic_visit(node)
        
    def visit_Name(self, node: ast.Name) -> None:
        if isinstance(node.ctx, ast.Store):
            name = node.id
            is_misleading = name in {'list', 'dict', 'str', 'int', 'set', 'tuple', 'float', 'bool', 'id', 'type', 'dir'}
            is_single_letter = len(name) == 1 and name not in {'i', 'j', 'k', 'x', 'y', 'z', 'a', 'b', '_', 'e'}
            is_meaningless = name in {'temp', 'data', 'info', 'stuff', 'var', 'obj', 'val', 'foo', 'bar'}
            is_hungarian = name.startswith(('str_', 'int_', 'list_', 'dict_', 'set_', 'b_'))
            is_too_long = len(name) > 35
            
            if is_misleading or is_single_letter or is_meaningless or is_hungarian or is_too_long:
                self._add_fact(node, "variable", name,
                    is_misleading=is_misleading,
                    is_single_letter=is_single_letter,
                    is_meaningless=is_meaningless,
                    is_hungarian=is_hungarian,
                    is_too_long=is_too_long
                )
        self.generic_visit(node)
