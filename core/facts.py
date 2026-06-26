import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST


class CodeFact(Fact):
    """
    حقيقة برمجية تمثل الخصائص المستخرجة من شجرة الـ AST.
    تحتوي على بيانات أولية (Primitive Types) مثل اسم الدالة، عدد الوسائط، عمق التداخل، الخ.
    يتم استخدامها كمدخل للنظام الخبير.
    """

    pass


class RuleViolation(Fact):
    """
    حقيقة لتسجيل الانتهاكات بهدف تقييم جودة الكود النهائي وخصم النقاط.
    يتم إنشاؤها بواسطة القواعد عند اكتشاف انتهاك لمبدأ من مبادئ الـ Clean Code.
    """

    pass
