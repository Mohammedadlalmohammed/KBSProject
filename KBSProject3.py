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


# ==========================================
# 1. طبقة البيانات (Facts) - قيم بسيطة فقط بدون AST Nodes
# ==========================================
class FunctionFact(Fact):
    """حقيقة تمثل خصائص الدالة"""

    pass


class LogicalNestingFact(Fact):
    """حقيقة تمثل مستوى التداخل المنطقي (If/For/While)"""

    pass


# ==========================================
# 2. طبقة النظام الخبير (Experta) - معزولة عن التوابع العادية
# ==========================================
class CleanCodeEngine(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.refactor_actions = {}  # لتخزين القرارات وإرسالها للمحول

    @DefFacts()
    def init_engine(self):
        yield Fact(status="ready")

    # القاعدة 1: الدوال الميتة (Dead Code)
    @Rule(FunctionFact(name=MATCH.name, length=1, is_empty=True))
    def rule_dead_code(self, name):
        self.refactor_actions[name] = "remove_node"

    # القاعدة 2: وسائط كثيرة (Data Clump Smell)
    @Rule(FunctionFact(name=MATCH.name, args_count=MATCH.count), TEST(lambda count: count > 3))
    def rule_too_many_args(self, name, count):
        self.refactor_actions[name] = "compress_args"

    # القاعدة 3: الدوال الطويلة جداً (Single Responsibility Principle)
    @Rule(FunctionFact(name=MATCH.name, length=MATCH.length), TEST(lambda length: length > 10))
    def rule_long_function(self, name, length):
        print(
            f"⚠️ [تحذير Clean Code]: الدالة '{name}' طويلة جداً ({length} أسطر). يُفضل تقسيمها."
        )

    # القاعدة 4: أسماء دوال مبهمة (Naming Conventions)
    @Rule(FunctionFact(name=MATCH.name, length=MATCH.length), TEST(lambda length: length < 3))
    def rule_bad_naming(self, name):
        print(f"⚠️ [تحذير Clean Code]: اسم الدالة '{name}' قصير جداً ومبهم.")

    # القاعدة 5: التداخل العميق (Arrow Anti-Pattern)
    @Rule(
        LogicalNestingFact(func_name=MATCH.name, depth=MATCH.depth),
        TEST(lambda depth: depth > 2),
    )
    def rule_deep_nesting(self, name, depth):
        print(
            f"⚠️ [تحذير Clean Code]: تداخل منطقي عميق (مستوى {depth}) في '{name}'. استخدم (Return المبكر / Guard Clauses)."
        )


# ==========================================
# 3. طبقة استخراج الحقائق (AST Analyzer)
# ==========================================
class FactExtractor(ast.NodeVisitor):
    """مهمته الوحيدة قراءة الكود واستخراج الحقائق وتمريرها للمحرك"""

    def __init__(self, engine):
        self.engine = engine
        self.current_function = None
        self.nesting_level = 0

    def visit_FunctionDef(self, node):
        self.current_function = node.name
        args_count = len(node.args.args)
        body_length = len(node.body)

        is_empty = False
        if body_length == 1 and isinstance(node.body[0], ast.Pass):
            is_empty = True

        # تصريح حقيقة الدالة للـ Engine كقيم أولية (Primitive Types)
        self.engine.declare(
            FunctionFact(
                name=node.name,
                name_length=len(node.name),
                args_count=args_count,
                length=body_length,
                is_empty=is_empty,
            )
        )

        self.generic_visit(node)
        self.current_function = None

    # تتبع التداخل المنطقي (Nesting)
    def visit_For(self, node):
        self._track_nesting(node)

    def visit_While(self, node):
        self._track_nesting(node)

    def visit_If(self, node):
        self._track_nesting(node)

    def _track_nesting(self, node):
        self.nesting_level += 1
        if self.current_function:
            self.engine.declare(
                LogicalNestingFact(
                    func_name=self.current_function, depth=self.nesting_level
                )
            )
        self.generic_visit(node)
        self.nesting_level -= 1


# ==========================================
# 4. طبقة التعديل (AST Transformer)
# ==========================================
class CleanCodeTransformer(ast.NodeTransformer):
    """مهمته الوحيدة تنفيذ القرارات التي اتخذها محرك Experta"""

    def __init__(self, actions_dict):
        self.actions = actions_dict

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        action = self.actions.get(node.name)

        if action == "remove_node":
            return None

        elif action == "compress_args":
            node.args = ast.arguments(
                posonlyargs=[],
                args=[ast.arg(arg="dto_params")],
                kwonlyargs=[],
                kw_defaults=[],
                defaults=[],
            )
            return node

        return node


# ==========================================
# المنسق العام (Orchestrator) للتجربة
# ==========================================
def run_expert_system(source_code):
    print("=== 1. تهيئة المحرك واستخراج الحقائق ===")
    engine = CleanCodeEngine()
    engine.reset()  # 🔴 خطوة إجبارية لعمل Experta

    tree = ast.parse(source_code)
    extractor = FactExtractor(engine)
    extractor.visit(tree)

    print("\n=== 2. تشغيل محرك الاستدلال ===")
    engine.run()

    print("\n=== 3. تطبيق التعديلات (Refactoring) ===")
    transformer = CleanCodeTransformer(engine.refactor_actions)
    clean_tree = transformer.visit(tree)
    ast.fix_missing_locations(clean_tree)

    print("\n--- الكود النهائي ---")
    print(ast.unparse(clean_tree))


# كود تجريبي سيئ
dirty_code = """
def f():
    pass

def process_payment(user_id, item_id, amount, currency, discount_code):
    for item in range(10):
        if item > 5:
            for x in range(3):
                print(item)

def god_object_function_doing_too_much():
    x = 1
    x = 2
    x = 3
    x = 4
    x = 5
    x = 6
    x = 7
    x = 8
    x = 9
    x = 10
    x = 11
"""

run_expert_system(dirty_code)
