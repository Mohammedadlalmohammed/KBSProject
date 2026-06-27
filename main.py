import ast
import collections
import logging

# Workaround for experta in Python 3.10+
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping  # type: ignore

from core.engine import CleanCodeExpertEngine
from core.extractor import ASTFactExtractor
from core.facts import CodeFact
from core.refactorer import ASTCodeRefactorer

# استخدام logging بدلاً من print للتحذيرات والنظام (حسب الطلب)، وسنكتفي بالطباعة العادية لتقرير الجودة النهائي
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def parse_code(source_code: str) -> ast.AST:
    """تحويل الكود النصي إلى شجرة AST."""
    return ast.parse(source_code)


def extract_facts(tree: ast.AST) -> ASTFactExtractor:
    """استخراج الحقائق من شجرة الـ AST."""
    extractor = ASTFactExtractor()
    extractor.visit(tree)
    return extractor


def run_expert_system(extractor: ASTFactExtractor) -> CleanCodeExpertEngine:
    """تهيئة وتشغيل النظام الخبير بناءً على الحقائق المستخرجة."""
    engine = CleanCodeExpertEngine()
    engine.reset()
    for fact in extractor.facts_list:
        engine.declare(CodeFact(**fact))
    engine.run()
    return engine


def print_report(engine: CleanCodeExpertEngine) -> None:
    """طباعة تقرير التقييم النهائي وقرارات النظام الخبير."""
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


def apply_refactoring(tree: ast.AST, engine: CleanCodeExpertEngine, extractor: ASTFactExtractor) -> str:
    """تطبيق قرارات النظام الخبير على الشجرة وإرجاع الكود كـ String."""
    decisions = engine.get_refactoring_decisions()
    refactorer = ASTCodeRefactorer(extractor.registry, decisions)
    cleaned_tree = refactorer.visit(tree)
    ast.fix_missing_locations(cleaned_tree)
    return ast.unparse(cleaned_tree)


def clean_code_advisor(source_code: str) -> str:
    """
    الدالة الرئيسية (Orchestrator).
    تقوم بربط الطبقات الثلاث: التحليل، الاستدلال، والتعديل.
    """
    logging.info("بدء تحليل الكود...")
    tree = parse_code(source_code)
    
    logging.info("استخراج الحقائق...")
    extractor = extract_facts(tree)
    
    logging.info("تشغيل محرك النظام الخبير...")
    engine = run_expert_system(extractor)
    
    print_report(engine)
    
    logging.info("تطبيق إعادة الهيكلة (Refactoring)...")
    cleaned_code = apply_refactoring(tree, engine, extractor)
    
    return cleaned_code


def main() -> None:
    """نقطة الدخول الرئيسية للاختبار والتشغيل."""
    dirty_code = '''
from typing import List

def calculate_average(numbers: List[float]) -> float:
    """حساب المتوسط الحسابي."""
    if not numbers:
        return 0.0
    return sum(numbers) / len(numbers)

def format_report(average: float) -> str:
    """تنسيق النتيجة للعرض."""
    return f"النتيجة النهائية هي: {average:.2f}"

def process_scores(scores: List[float]) -> str:
    """
    المنسق الرئيسي (Orchestrator). 
    يقوم باستدعاء الدوال الفرعية لترتيب المهام.
    """
    avg = calculate_average(scores)
    return format_report(avg)
'''

    print("=== Source Code (Input) ===")
    print(dirty_code.strip())

    print("\n" + "⚙️  Running Clean Code Expert System ".ljust(70, "="))
    clean_result = clean_code_advisor(dirty_code)

    print("\n" + "✨ Refactored Code (Output) ".ljust(70, "="))
    print(clean_result)
    print("=" * 70)


if __name__ == "__main__":
    main()
