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
# الطبقة 1: تعريف الحقائق المجردة (لا تحتوي على أي كائن AST معقد)
# =====================================================================
class CodeFact(Fact):
    """حقيقة برمجية مجردة تحمل قيم أولية (Primitives) فقط"""

    pass


# =====================================================================
# الطبقة 2: محرك القواعد المنفصل تماماً (Pure Inference Engine)
# =====================================================================
class CleanCodeExpertEngine(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.decisions = []  # المخزن النظيف للقرارات الصادرة

    # 1. قاعدة: الوسائط الكثيرة (> 3 وسائط)
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, args_count=MATCH.c),
        TEST(lambda c: c > 3),
    )
    def rule_too_many_args(self, id, name, c):
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "type": "REFACTOR",
                "action": "COMPRESS_ARGS",
                "reason": f"الدالة تحتوي على {c} وسائط (المرجع ينصح بحد أقصى 3)",
            }
        )

    # 2. قاعدة: الكود الميت (دالة تحتوي فقط على pass)
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, is_empty=True))
    def rule_dead_code(self, id, name):
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "type": "REFACTOR",
                "action": "REMOVE_NODE",
                "reason": "دالة ميتة (Dead Code) لا تؤدي أي وظيفة برمجية",
            }
        )

    # 3. قاعدة: استخدام Flag Arguments (انتهاك الـ Single Responsibility)
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_flag_arg=True))
    def rule_flag_argument(self, id, name):
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "type": "VIOLATION_WARNING",
                "action": "FLAG_WARNING",
                "reason": "تمرير Boolean Flag يعني أن الدالة تتخذ مسارين، يجب فصلها لدالتين",
            }
        )

    # 4. قاعدة: الدوال الطويلة (أكثر من 6 أسطر)
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, body_lines=MATCH.lines),
        TEST(lambda lines: lines > 6),
    )
    def rule_long_function(self, id, name, lines):
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "type": "VIOLATION_WARNING",
                "action": "LONG_FUNC_WARNING",
                "reason": f"طول الدالة ({lines} أسطر) يتجاوز المعيار النظيف (الموصى به 6 كحد أقصى)",
            }
        )


# =====================================================================
# الطبقة 3: مستخرج الحقائق (AST Analyzer)
# =====================================================================
class ASTFactExtractor(ast.NodeVisitor):
    def __init__(self):
        self.facts_list = []
        self.registry = {}  # جسر الربط: { node_id : ast_node }

    def visit_FunctionDef(self, node):
        n_id = id(node)
        self.registry[n_id] = node

        # استخلاص الخصائص
        args_count = len(node.args.args)
        is_empty = len(node.body) == 1 and isinstance(node.body[0], ast.Pass)
        body_lines = len(node.body)

        # فحص وجود منطق True/False في القيم الافتراضية
        has_flag = any(
            isinstance(d, ast.Constant) and isinstance(d.value, bool)
            for d in node.args.defaults
        )

        self.facts_list.append(
            {
                "node_id": n_id,
                "func_name": node.name,
                "args_count": args_count,
                "is_empty": is_empty,
                "has_flag_arg": has_flag,
                "body_lines": body_lines,
            }
        )
        self.generic_visit(node)


# =====================================================================
# الطبقة 4: منفذ التعديلات برمجياً (AST Refactorer)
# =====================================================================
class ASTCodeRefactorer(ast.NodeTransformer):
    def __init__(self, node_registry, decisions):
        self.registry = node_registry
        # تجميع القرارات لكل كائن برمجى
        self.actions_map = {}
        for d in decisions:
            nid = d["node_id"]
            self.actions_map.setdefault(nid, []).append(d["action"])

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        nid = id(node)

        if nid in self.actions_map:
            actions = self.actions_map[nid]

            if "REMOVE_NODE" in actions:
                return None  # مسح الدالة من الـ AST

            if "COMPRESS_ARGS" in actions:
                # استبدال الوسائط المبعثرة بكائن DTO واحد
                node.args = ast.arguments(
                    posonlyargs=[],
                    args=[ast.arg(arg="request_dto")],
                    kwonlyargs=[],
                    kw_defaults=[],
                    defaults=[],
                )
        return node


# =====================================================================
# المايسترو: مدير تشغيل المترجم (Orchestrator)
# =====================================================================
def clean_code_pipeline(source_code: str):
    tree = ast.parse(source_code)

    # 1. تحليل الكود
    extractor = ASTFactExtractor()
    extractor.visit(tree)

    # 2. إرسال الحقائق المجردة للنظام الخبير المنفصل
    engine = CleanCodeExpertEngine()
    engine.reset()
    for fact_data in extractor.facts_list:
        engine.declare(CodeFact(**fact_data))
    engine.run()

    # 3. طباعة تقرير الخبير
    print("=== تقرير فحص النظام الخبير (Uncle Bob Rules) ===")
    for dec in engine.decisions:
        icon = "🛠️ (إصلاح تلقائي)" if dec["type"] == "REFACTOR" else "⚠️ (تحذير هيكلي)"
        print(f"{icon} الدالة [{dec['func_name']}]: {dec['reason']}")

    # 4. تنفيذ تعديلات الـ AST إعادة التوليد
    refactorer = ASTCodeRefactorer(extractor.registry, engine.decisions)
    cleaned_tree = refactorer.visit(tree)
    ast.fix_missing_locations(cleaned_tree)

    return ast.unparse(cleaned_tree)


# --- اختبار المترجم على كود تجريبي يخرق القواعد ---
dirty_code = """
def create_user(name, age, email, address, phone, is_vip=True):
    print("val 1")
    print("val 2")
    print("val 3")
    print("val 4")
    print("val 5")
    print("val 6")
    print("val 7")

def deprecated_old_function():
    pass

def add(a, b):
    return a + b
"""

clean_result = clean_code_pipeline(dirty_code)
print("\n=== الكود النهائي بعد تنظيفه برمجياً ===")
print(clean_result)
