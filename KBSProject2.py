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
# import experta


# ==========================================
# 1. تعريف الحقائق (Facts)
# ==========================================
class FunctionFact(Fact):
    """تمثيل برمجى لخصائص الدالة المستخرجة من الـ AST"""

    name = Field(str, mandatory=True)
    args_count = Field(int, mandatory=True)
    is_empty = Field(bool, mandatory=True)
    node_ref = Field(object, mandatory=True)


# ==========================================
# 2. بناء محرك القواعد (Knowledge Engine)
# ==========================================
class CleanCodeEngine(KnowledgeEngine):
    def __init__(self, transformer):
        super().__init__()
        self.transformer = transformer  # مرجع لأداة التعديل لتسجيل القرارات

    # القاعدة الأولى: تقليص عدد الوسائط الكثيرة (Uncle Bob: Arguments Rule)
    @Rule(
        FunctionFact(
            name=MATCH.name,
            args_count=MATCH.count,
            node_ref=MATCH.node,
            # إطلاق القاعدة إذا كان عدد الوسائط أكبر من 3
            # إطلاق القاعدة إذا كان عدد الوسائط أكبر من 3
            # args_count=L()
        ),
        TEST(lambda count: count > 3),
    )
    def rule_too_many_arguments(self, name, count, node):
        print(
            f"[انتهاك Clean Code] الدالة '{name}' تحتوي على {count} من الوسائط. المرجع ينصح بدمجها."
        )
        # نرسل إشارة للمحول لتجميع الوسائط في قاموس أو كائن موحد
        self.transformer.mark_for_refactor(node, action="compress_arguments")

    # القاعدة الثانية: حذف الدوال الميتة/الفارغة (Dead Code Rule)
    @Rule(FunctionFact(name=MATCH.name, is_empty=True, node_ref=MATCH.node))
    def rule_remove_empty_functions(self, name, node):
        print(f"[انتهاك Clean Code] الدالة '{name}' فارغة ولا تؤدي وظيفة. سيتم حذفها.")
        self.transformer.mark_for_refactor(node, action="remove_node")


# ==========================================
# 3. مستخرج الحقائق ومحول الكود (AST Visitor & Transformer)
# ==========================================
class CleanCodeTransformer(ast.NodeTransformer):
    def __init__(self):
        self.refactor_actions = {}
        self.engine = CleanCodeEngine(self)

    def mark_for_refactor(self, node, action):
        """تسجيل الإجراء المطلوب تنفيذه من النظام الخبير"""
        self.refactor_actions[node] = action

    def analyze_and_infer(self, tree):
        """المرحلة الأولى والثانية: استخراج الحقائق وتشغيل نظام الاستدلال"""
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # حساب عدد الوسائط
                args_count = len(node.args.args)

                # فحص ما إذا كانت الدالة فارغة (تحتوي فقط على pass أو docstring)
                is_empty = False
                if len(node.body) == 1 and isinstance(node.body[0], ast.Pass):
                    is_empty = True

                # إعلان الحقيقة للنظام الخبير
                self.engine.declare(
                    FunctionFact(
                        name=node.name,
                        args_count=args_count,
                        is_empty=is_empty,
                        node_ref=node,
                    )
                )

        # تشغيل محرك القواعد المتطابقة
        self.engine.reset()
        self.engine.run()

    def visit_FunctionDef(self, node):
        """المرحلة الثالثة: تعديل الكود بناءً على أوامر النظام الخبير"""
        self.generic_visit(node)  # معالجة الدوال المتداخلة أولاً

        if node in self.refactor_actions:
            action = self.refactor_actions[node]

            if action == "compress_arguments":
                # تعديل الوسائط لتصبح وسيطاً واحداً مجمعاً باسم 'params_dict'
                new_args = ast.arguments(
                    posonlyargs=[],
                    args=[ast.arg(arg="params_dict")],
                    kwonlyargs=[],
                    kw_defaults=[],
                    defaults=[],
                )
                node.args = new_args
                return node

            elif action == "remove_node":
                # إرجاع None في NodeTransformer يعنى حذف العقدة تماماً من الكود
                return None

        return node


# ==========================================
# 4. تجربة النظام الخبير على كود سيئ (Dirty Code)
# ==========================================
dirty_code = """
def process_user_data(user_id, username, email, age, country, role):
    print(username, email)

def temporary_placeholder_function():
    pass

def valid_clean_function(x, y):
    return x + y
"""

print("--- بدء تحليل الكود واستدعاء النظام الخبير ---")
# تحويل الكود النصي إلى شجرة AST
source_tree = ast.parse(dirty_code)

# إنشاء المحول وتشغيل النظام الخبير
transformer = CleanCodeTransformer()
transformer.analyze_and_infer(source_tree)

print("\n--- جاري إعادة هيكلة الكود وتنظيفه ---")
# تطبيق التعديلات برمجياً على الشجرة
clean_tree = transformer.visit(source_tree)
ast.fix_missing_locations(clean_tree)

# تحويل شجرة الـ AST النظيفة إلى كود نصي مرة أخرى
clean_code = ast.unparse(clean_tree)

print("\n--- الكود النظيف النهائي (Clean Code) ---")
print(clean_code)
