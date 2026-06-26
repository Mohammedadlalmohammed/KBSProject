import ast
import collections

# Workaround for experta in Python 3.10+
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping

from core.facts import CodeFact
from core.extractor import ASTFactExtractor
from core.refactorer import ASTCodeRefactorer
from core.engine import CleanCodeExpertEngine

def clean_code_advisor(source_code: str):
    """
    الدالة الرئيسية (Orchestrator).
    تقوم بربط الطبقات الثلاث: التحليل، الاستدلال، والتعديل.
    """
    # 1. تحويل الكود النصي إلى شجرة AST
    tree = ast.parse(source_code)

    # 2. استخراج الحقائق
    extractor = ASTFactExtractor()
    extractor.visit(tree)

    # 3. تشغيل النظام الخبير
    engine = CleanCodeExpertEngine()
    engine.reset()
    # تمرير الحقائق المستخرجة إلى المحرك
    for fact in extractor.facts_list:
        engine.declare(CodeFact(**fact))
    
    engine.run()

    # 4. طباعة تقرير الجودة
    print("=" * 70)
    print(f"📊 Clean Code Assessment Score: {engine.score} / 100")
    print("=" * 70)
    print("⚠️ Problems Detected & Strategies:")
    
    decisions = engine.get_refactoring_decisions()
    if not decisions:
        print("  ✅ لا توجد مشاكل، الكود نظيف!")
    else:
        for dec in decisions:
            print(f" - [{dec['level']}] Function '{dec['func_name']}': {dec['violation']}")
            print(f"   💡 Strategy: {dec['strategy']}")

    # 5. تطبيق التعديلات برمجياً (Refactoring)
    refactorer = ASTCodeRefactorer(extractor.registry, decisions)
    cleaned_tree = refactorer.visit(tree)
    ast.fix_missing_locations(cleaned_tree)

    # إرجاع الكود بعد التعديل
    return ast.unparse(cleaned_tree)


# =====================================================================
# اختبار الكود (Test Scenario)
# =====================================================================
if __name__ == "__main__":
    # كود سيء ينتهك تقريباً جميع القواعد
    dirty_code = """
numbers = [1, 2, 3, 4, 5]
squared_numbers = []

for n in numbers:
    squared_numbers.append(n * n)

print(squared_numbers) # النتيجة: [1, 4, 9, 16, 25]
"""

    print("=== Source Code (Input) ===")
    print(dirty_code)
    
    print("\n" + "⚙️  Running Clean Code Expert System ".ljust(70, "="))
    clean_result = clean_code_advisor(dirty_code)
    
    print("\n" + "✨ Refactored Code (Output) ".ljust(70, "="))
    print(clean_result)
    print("=" * 70)
