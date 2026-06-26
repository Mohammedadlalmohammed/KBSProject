import ast
import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import (
    MATCH,
    NOT,
    Fact,
    KnowledgeEngine,
    Rule,
    AS,
    OR,
    DefFacts,
    TEST,
    Field,
)


# =====================================================================
# الطبقة 1: تعريف الحقائق (Facts)
# =====================================================================
class CodeFact(Fact):
    pass


class RuleViolation(Fact):
    pass


# =====================================================================
# الطبقة 2: العقل الخبير (Experta Engine) - قواعد Mariano Anaya و PEP
# =====================================================================
class PythonCleanCodeEngine(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.decisions = []
        self.score = 100

    # 1. قاعدة كثرة الوسائط
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, args_count=MATCH.c),
        TEST(lambda c: c > 4),
    )
    def rule_too_many_args(self, id, name, c):
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "High",
                "violation": f"Too Many Parameters ({c})",
                "action": "COMPRESS_ARGS",
                "strategy": "استخدام Parameter Object لتقليل عدد الوسائط الممررة.",
            }
        )

    # 2. قاعدة التداخل العميق (Arrow Anti-Pattern)
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, nesting_depth=MATCH.depth),
        TEST(lambda depth: depth > 3),
    )
    def rule_deep_nesting(self, id, name, depth):
        self.declare(RuleViolation(penalty=20))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "High",
                "violation": f"Deep Nesting (Depth: {depth})",
                "action": "APPLY_GUARD_CLAUSES",
                "strategy": "استخدام Guard Clauses لقلب الشروط والخروج المبكر.",
            }
        )

    # 3. قاعدة بايثون الصارمة: Mutable Default Arguments
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_mutable_default=True))
    def rule_mutable_defaults(self, id, name):
        self.declare(RuleViolation(penalty=20))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "High",
                "violation": "Mutable Default Argument (e.g. [])",
                "action": "FIX_MUTABLE_DEFAULTS",
                "strategy": "استبدال القيمة بـ None، ثم تهيئتها داخل الدالة لمنع تسرب الذاكرة.",
            }
        )

    # 4. قاعدة بايثون الصارمة: Bare Excepts
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_bare_except=True))
    def rule_bare_except(self, id, name):
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "High",
                "violation": "Bare Except (except:)",
                "action": "FIX_BARE_EXCEPT",
                "strategy": "تحديد نوع الاستثناء بدلاً من التقاط كل شيء (except Exception as e:).",
            }
        )

    # 5. غياب الـ Docstrings (PEP 257)
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_docstring=False))
    def rule_missing_docstring(self, id, name):
        self.declare(RuleViolation(penalty=5))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "Low",
                "violation": "Missing Docstring",
                "action": "NONE",
                "strategy": "كتابة توثيق يصف عمل الدالة ومخرجاتها.",
            }
        )

    # 6. غياب التلميحات النوعية (Type Hints - PEP 484)
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, missing_type_hints=True))
    def rule_missing_type_hints(self, id, name):
        self.declare(RuleViolation(penalty=10))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "Medium",
                "violation": "Missing Type Hints",
                "action": "NONE",
                "strategy": "إضافة توصيف ثابت للأنواع (Type Annotations) للمدخلات.",
            }
        )

    # حساب التقييم
    @Rule(RuleViolation(penalty=MATCH.p))
    def calculate_score(self, p):
        self.score -= p


# =====================================================================
# الطبقة 3: مستخرج الحقائق (AST Pythonic Analyzer)
# =====================================================================
class ASTPythonicExtractor(ast.NodeVisitor):
    def __init__(self):
        self.facts_list = []
        self.registry = {}

    def _get_nesting_depth(self, node, current_depth=0):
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

        # استخراج الخصائص الأساسية
        args_count = len(node.args.args)
        nesting_depth = self._get_nesting_depth(node)

        # فحص القوائم والقواميس في القيم الافتراضية
        has_mutable = any(
            isinstance(d, (ast.List, ast.Dict, ast.Set)) for d in node.args.defaults
        )

        # فحص وجود except بدون نوع
        has_bare_except = any(
            isinstance(h, ast.ExceptHandler) and h.type is None for h in ast.walk(node)
        )

        has_docstring = ast.get_docstring(node) is not None

        missing_hints = not node.returns or any(
            arg.annotation is None for arg in node.args.args if arg.arg != "self"
        )

        self.facts_list.append(
            {
                "node_id": n_id,
                "func_name": node.name,
                "args_count": args_count,
                "nesting_depth": nesting_depth,
                "has_mutable_default": has_mutable,
                "has_bare_except": has_bare_except,
                "has_docstring": has_docstring,
                "missing_type_hints": missing_hints,
            }
        )
        self.generic_visit(node)


# =====================================================================
# الطبقة 4: منفذ التعديلات (AST Pythonic Refactorer)
# =====================================================================
class ASTPythonicRefactorer(ast.NodeTransformer):
    def __init__(self, node_registry, decisions):
        self.registry = node_registry
        self.actions_map = {}
        for d in decisions:
            self.actions_map.setdefault(d["node_id"], []).append(d["action"])

    def flatten_nested_ifs(self, statements):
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

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        nid = id(node)
        if nid in self.actions_map:
            actions = self.actions_map[nid]

            if "FIX_MUTABLE_DEFAULTS" in actions:
                for i, default in enumerate(node.args.defaults):
                    if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                        node.args.defaults[i] = ast.Constant(value=None)

            if "COMPRESS_ARGS" in actions:
                node.args = ast.arguments(
                    posonlyargs=[],
                    args=[ast.arg(arg="request_dto")],
                    kwonlyargs=[],
                    kw_defaults=[],
                    defaults=[],
                )

            if "APPLY_GUARD_CLAUSES" in actions:
                node.body = self.flatten_nested_ifs(node.body)
        return node

    def visit_ExceptHandler(self, node):
        self.generic_visit(node)
        if node.type is None:  # استبدال except الأعمى
            node.type = ast.Name(id="Exception", ctx=ast.Load())
            node.name = "e"
        return node


# =====================================================================
# مشغل النظام الخبير
# =====================================================================
def python_clean_code_advisor(source_code: str):
    tree = ast.parse(source_code)

    extractor = ASTPythonicExtractor()
    extractor.visit(tree)

    engine = PythonCleanCodeEngine()
    engine.reset()
    for fact in extractor.facts_list:
        engine.declare(CodeFact(**fact))
    engine.run()

    print("=" * 60)
    print(f"📊 Clean Code Score (Python Edition): {engine.score} / 100")
    print("=" * 60)
    print("⚠️ تقرير فحص النظام الخبير:")
    for dec in engine.decisions:
        print(f" - [{dec['level']}] الدالة '{dec['func_name']}': {dec['violation']}")
        print(f"   الاستراتيجية: {dec['strategy']}")

    refactorer = ASTPythonicRefactorer(extractor.registry, engine.decisions)
    cleaned_tree = refactorer.visit(tree)
    ast.fix_missing_locations(cleaned_tree)

    return ast.unparse(cleaned_tree)


# =====================================================================
# الكود التجريبي الذي ينتهك المعايير
# =====================================================================
input_code = """
def process_data(data, user, db, cache, config, items=[]):
    try:
        if data:
            if user:
                if db:
                    if cache:
                        items.append(data)
                        save_to_db(db, items)
    except:
        print("حدث خطأ")
"""

print("Source Code (Input):\n", input_code)
clean_result = python_clean_code_advisor(input_code)

print("\n" + "=" * 60)
print("✅ Refactored Code (Snippet):")
print("=" * 60)
print(clean_result)
