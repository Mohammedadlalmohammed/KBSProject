import ast
from typing import Any, Dict, List, Set


class ASTFactExtractor(ast.NodeVisitor):
    """
    يقوم بزيارة شجرة الكود (AST) لاستخراج الخصائص (Facts)
    بدون إجراء أي تعديل على الكود.
    """

    def __init__(self) -> None:
        """تهيئة مستخرج الحقائق."""
        self.facts_list: List[Dict[str, Any]] = []
        self.registry: Dict[int, ast.AST] = {}  # قاموس للربط بين معرف العقدة والكائن الأصلي

    def _get_nesting_depth(self, node: ast.AST, current_depth: int = 0) -> int:
        """
        دالة مساعدة لحساب أقصى عمق تداخل للشروط والحلقات.

        :param node: عقدة شجرة الكود (AST)
        :param current_depth: العمق الحالي
        :return: أقصى عمق تداخل
        """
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

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        """
        زيارة عقدة تعريف الدالة لاستخراج الحقائق منها.

        :param node: عقدة الدالة
        """
        n_id = id(node)
        self.registry[n_id] = node

        # 1. استخراج الأساسيات
        args_count = len(node.args.args)
        nesting_depth = self._get_nesting_depth(node)
        is_empty = len(node.body) == 1 and isinstance(node.body[0], ast.Pass)

        # 2. استخراج عدد استدعاءات الدوال والمسؤوليات المتعددة
        calls = [n for n in ast.walk(node) if isinstance(n, ast.Call)]
        concern_keywords = [
            "validate", "save", "send", "email", "update",
            "archive", "notify", "create", "process",
        ]
        concerns: Set[str] = set()
        for call in calls:
            if isinstance(call.func, ast.Name):
                for kw in concern_keywords:
                    if kw in call.func.id:
                        concerns.add(kw)

        # 3. فحص الأرقام السحرية
        has_magic = any(
            isinstance(n, ast.Constant)
            and isinstance(n.value, (int, float))
            and n.value not in [0, 1]
            for n in ast.walk(node)
        )

        # 4. فحص الـ Mutable Defaults (قائمة، قاموس، مجموعة)
        has_mutable = any(
            isinstance(d, (ast.List, ast.Dict, ast.Set)) for d in node.args.defaults
        )

        # 5. فحص وجود Except عشوائي بدون نوع
        has_bare_except = any(
            isinstance(h, ast.ExceptHandler) and h.type is None for h in ast.walk(node)
        )

        # 6. التوثيق والتلميحات النوعية
        has_docstring = ast.get_docstring(node) is not None
        missing_hints = not node.returns or any(
            arg.annotation is None for arg in node.args.args if arg.arg != "self"
        )

        # تجميع الحقائق المستخرجة
        self.facts_list.append(
            {
                "node_id": n_id,
                "func_name": node.name,
                "args_count": args_count,
                "nesting_depth": nesting_depth,
                "is_empty": is_empty,
                "concerns_count": len(concerns),
                "has_magic_numbers": has_magic,
                "has_mutable_default": has_mutable,
                "has_bare_except": has_bare_except,
                "has_docstring": has_docstring,
                "missing_type_hints": missing_hints,
            }
        )

        self.generic_visit(node)
