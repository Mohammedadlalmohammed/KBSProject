import ast


class ASTFactExtractor(ast.NodeVisitor):
    """
    يقوم بزيارة شجرة الكود (AST) لاستخراج الخصائص (Facts)
    بدون إجراء أي تعديل على الكود.
    """

    def __init__(self):
        self.facts_list = []
        self.registry = {}  # قاموس للربط بين معرف العقدة (node_id) والكائن الأصلي

    def _get_nesting_depth(self, node, current_depth=0):
        """دالة مساعدة لحساب أقصى عمق تداخل للشروط والحلقات"""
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

    def visit_FunctionDef(self, node):
        n_id = id(node)
        self.registry[n_id] = node

        # 1. استخراج الأساسيات
        args_count = len(node.args.args)
        nesting_depth = self._get_nesting_depth(node)
        is_empty = len(node.body) == 1 and isinstance(node.body[0], ast.Pass)

        # 2. استخراج عدد استدعاءات الدوال والمسؤوليات المتعددة
        calls = [n for n in ast.walk(node) if isinstance(n, ast.Call)]
        concern_keywords = [
            "validate",
            "save",
            "send",
            "email",
            "update",
            "archive",
            "notify",
            "create",
            "process",
        ]
        concerns = set()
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

    # def visit_For(self, node):
    #     # المنطق: هل الحلقة تقوم بإنشاء قائمة (list) عبر append؟
    #     is_simple_loop = False
    #     if len(node.body) == 1 and isinstance(node.body[0], ast.Expr):
    #         expr = node.body[0].value
    #         # فحص إذا كان الكود هو: list.append(...)
    #         # if isinstance(expr, ast.Call) and isinstance(expr.func, ast.Attribute):
    #         #     if expr.func.attr == "append":
    #         #         is_simple_loop = True

    #     # يمكنك إضافة هذه المعلومة إلى قائمة الحقائق أو سجل العقد
    #     # ملاحظة: بما أنك تزور الدوال (FunctionDef)، يفضل تخزين هذه المعلومة
    #     # في سجل العقد المرتبط بالدالة الحالية
    #     if is_simple_loop:
    #         # يمكنك إضافتها لـ self.facts_list إذا كانت الحلقة داخل دالة
    #         # أو تمييزها برمجياً ليتم معالجتها لاحقاً
    #         print(
    #             f"Found a simple loop that can be a list comprehension at line {node.lineno}"
    #         )

    #     self.generic_visit(node)
