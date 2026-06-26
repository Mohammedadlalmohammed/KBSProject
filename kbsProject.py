import ast
import collections
import math


if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST


class Greetings(KnowledgeEngine):
    @DefFacts()
    def _initial_action(self):
        yield Fact(
            code="""
def process_user_registration(user_id, username, email, password, age, country, city, postal_code, phone_number, is_admin, send_welcome_email):
    # المشكلة 1: الدالة تأخذ 11 معامل (Parameter) وهو عدد ضخم جداً ويصعب صيانته!
    
    if user_id is not None:
        if len(username) >= 3:
            if "@" in email:
                if len(password) >= 8:
                    # المشكلة 2: تداخل شروط IF (Nested IFs) يصنع عمقاً كبيراً جداً في شجرة AST
                    if age >= 18:
                        if country == "Egypt":
                            if city != "":
                                print(f"مرحباً {username}، تم تسجيلك بنجاح في {city}.")
                                if send_welcome_email:
                                    print("تم إرسال بريد الترحيب.")
                                return True
                            else:
                                print("المدينة فارغة!")
                        else:
                            print("الخدمة غير مدعومة خارج مصر حالياً.")
                    else:
                        print("العمر أصغر من السن القانوني.")
                else:
                    print("كلمة المرور قصيرة جداً.")
            else:
                print("البريد الإلكتروني غير صالح.")
        else:
            print("اسم المستخدم قصير.")
    return False

# تجربة تشغيل الدالة ببيانات كثيرة ومربكة
process_user_registration(1, "ahmed", "ahmed@email.com", "12345678", 25, "Egypt", "Cairo", "12345", "012345", False, True)
"""
        )

    @Rule()
    def optimizeMaxDepth(self):
        pass
    @Rule(Fact(code=MATCH.c))
    def test(self,c):
        tree = ast.parse(c)
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                print(f"اسم التابع: {node.name}")
                
                # جلب المعاملات العادية للتابع
                parameters = [param.arg for param in node.args.args]
                
                print(f"المعاملات (Parameters): {parameters}")

    


engine = Greetings()
engine.reset()
engine.run()