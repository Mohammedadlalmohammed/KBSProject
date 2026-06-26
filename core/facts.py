from experta import Fact

class CodeFact(Fact):
    """
    حقيقة برمجية تمثل الخصائص المستخرجة من شجرة الـ AST.
    تحتوي على بيانات أولية (Primitive Types) مثل اسم الدالة، عدد الوسائط، عمق التداخل، الخ.
    """
    pass

class RuleViolation(Fact):
    """
    حقيقة لتسجيل الانتهاكات بهدف تقييم جودة الكود النهائي وخصم النقاط.
    """
    pass
