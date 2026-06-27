import ast
from typing import Any, Dict, List, Optional, Set


class ArgReplacer(ast.NodeTransformer):
    """مستبدل يقوم بتحويل المتغيرات المحددة إلى سمات (Attributes) لـ dto_request"""

    def __init__(self, arg_names: Set[str]) -> None:
        self.arg_names = arg_names

    def visit_Name(self, node: ast.Name) -> ast.AST:
        """زيارة عقدة الاسم واستبدالها إذا كانت ضمن المتغيرات المستهدفة."""
        # نستهدف فقط حالات القراءة (Load) للمتغيرات التي كانت وسائط للدالة
        if isinstance(node.ctx, ast.Load) and node.id in self.arg_names:
            return ast.Attribute(
                value=ast.Name(id="dto_request", ctx=ast.Load()),
                attr=node.id,
                ctx=ast.Load(),
            )
        return node


class ASTCodeRefactorer(ast.NodeTransformer):
    """
    يستقبل قائمة القرارات من المحرك (Engine)
    ويطبق التعديلات المناسبة على الـ AST.
    """

    def __init__(
        self, node_registry: Dict[int, ast.AST], decisions: List[Dict[str, Any]]
    ) -> None:
        """تهيئة المصلح (Refactorer)."""
        self.registry = node_registry
        self.actions_map: Dict[int, List[str]] = {}
        for d in decisions:
            if "action" in d and d["action"] != "NONE":
                if "node_id" in d.keys():
                    self.actions_map.setdefault(d["node_id"], []).append(d["action"])

    def _flatten_nested_ifs(self, statements: List[ast.stmt]) -> List[ast.stmt]:
        """دالة مساعدة لتحويل الشروط المتداخلة إلى Guard Clauses"""
        guard_clauses = []
        inner_body = statements

        while (
            len(inner_body) > 0
            and isinstance(inner_body[0], ast.If)
            and not inner_body[0].orelse
        ):
            if_node = inner_body[0]
            # قلب الشرط: if not (condition) -> return
            inverted_test = ast.UnaryOp(op=ast.Not(), operand=if_node.test)
            guard = ast.If(test=inverted_test, body=[ast.Return(value=None)], orelse=[])
            guard_clauses.append(guard)
            inner_body = if_node.body

        return guard_clauses + inner_body

    def visit_FunctionDef(self, node: ast.FunctionDef) -> Optional[ast.FunctionDef]:
        """تطبيق التعديلات على الدالة بناءً على القرارات."""
        # 1. استخراج القرارات الخاصة بهذه الدالة
        nid = id(node)
        actions = self.actions_map.get(nid, [])

        # 2. التعامل مع حذف الدالة
        if "REMOVE_NODE" in actions:
            return None

        # 3. معالجة جسم الدالة (Generic Visit) للعمليات الأخرى
        self.generic_visit(node)

        # 4. تطبيق التعديلات بناءً على القرارات
        if "FIX_MUTABLE_DEFAULTS" in actions:
            for i, default in enumerate(node.args.defaults):
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    node.args.defaults[i] = ast.Constant(value=None)

        if "COMPRESS_ARGS" in actions:
            # أ- حفظ أسماء المتغيرات القديمة
            old_arg_names = {a.arg for a in node.args.args}

            # ب- تحديث جسم الدالة لاستخدام dto_request بدلاً من الأسماء القديمة
            replacer = ArgReplacer(old_arg_names)
            node.body = [replacer.visit(stmt) for stmt in node.body]

            # ج- تغيير توقيع الدالة ليصبح argument واحداً فقط
            node.args = ast.arguments(
                posonlyargs=[],
                args=[ast.arg(arg="dto_request")],
                kwonlyargs=[],
                kw_defaults=[],
                defaults=[],
            )

        if "APPLY_GUARD_CLAUSES" in actions:
            node.body = self._flatten_nested_ifs(node.body)

        return node

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.ExceptHandler:
        """تحويل الـ Bare Except إلى معالجة استثناء محددة."""
        self.generic_visit(node)
        if node.type is None:
            node.type = ast.Name(id="Exception", ctx=ast.Load())
            node.name = "e"
        return node
