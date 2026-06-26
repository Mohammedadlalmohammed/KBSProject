"""
قواعد التسمية (Naming Conventions) - 10 قواعد.
R1: Misleading Names  |  R2: Single Letter Variables
R3: Meaningless Names |  R4: Non-Snake_Case Functions
R5: Non-CamelCase Classes  |  R6: Constants Not ALL_CAPS
R7: Hungarian Notation  |  R8: Excessively Long Names
R9: Consecutive Underscores  |  R10: Shadowing Built-ins
"""
import collections
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping

from experta import MATCH, Rule

from core.facts import CodeFact, RuleViolation


class NamingConventionsRules:
    """
    مجموعة قواعد تتعلق بتسميات المتغيرات والدوال والكلاسات.
    تحتوي على 10 قواعد لتغطية أنماط التسمية السيئة.
    """

    # ───────────────────────────────────────────────────────────
    #  R1: Misleading Names (استخدام أسماء مدمجة كمتغيرات)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_misleading=True))
    def rule_01_misleading_name(self, name: str) -> None:
        """تحذير عند استخدام اسم مدمج (built-in) كمتغير."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R1: Misleading Name '{name}'",
            "action": "NONE",
            "strategy": (
                f"تجنب استخدام '{name}' كاسم لمتغير لأنه يُغطي دالة/نوع مدمج في Python. "
                "استخدم اسماً أكثر وصفاً مثل: user_list بدلاً من list."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R2: Single Letter Variables
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_single_letter=True))
    def rule_02_single_letter_variable(self, name: str) -> None:
        """تحذير عند استخدام متغير من حرف واحد."""
        self.declare(RuleViolation(penalty=3))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R2: Single Letter Variable '{name}'",
            "action": "NONE",
            "strategy": (
                f"المتغير '{name}' قصير جداً ولا يعبّر عن محتواه. "
                "استخدم اسماً وصفياً (مثل: counter, index, item)."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R3: Meaningless Names
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_meaningless=True))
    def rule_03_meaningless_name(self, name: str) -> None:
        """تحذير عند استخدام أسماء غير معبرة."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R3: Meaningless Name '{name}'",
            "action": "NONE",
            "strategy": (
                f"المتغير '{name}' غير معبر عن محتواه الفعلي. "
                "استبدله باسم يصف الغرض (مثل: user_data بدل data, current_temp بدل temp)."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R4: Non-Snake_Case Function Name
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, is_snake_case=False))
    def rule_04_non_snake_case_func(self, name: str) -> None:
        """تحذير عند عدم اتباع نمط snake_case للدوال."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R4: Non-Snake_Case Function '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' لا تتبع نمط snake_case الموصى به في PEP 8. "
                "مثال: calculateArea → calculate_area."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R5: Non-CamelCase Class Name
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, is_camel_case=False))
    def rule_05_non_camel_case_class(self, name: str) -> None:
        """تحذير عند عدم اتباع نمط CamelCase للفئات."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R5: Non-CamelCase Class '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' لا تتبع نمط CamelCase الموصى به في PEP 8. "
                "مثال: my_class → MyClass."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R7: Hungarian Notation
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_hungarian=True))
    def rule_07_hungarian_notation(self, name: str) -> None:
        """تحذير عند استخدام بادئات أنواع البيانات في الأسماء."""
        self.declare(RuleViolation(penalty=3))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R7: Hungarian Notation '{name}'",
            "action": "NONE",
            "strategy": (
                f"تجنب إضافة النوع في اسم المتغير مثل '{name}'. "
                "Python تستخدم Type Hints بدلاً من ذلك: name: str = 'test'."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R8: Excessively Long Names
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_too_long=True))
    def rule_08_too_long_name(self, name: str) -> None:
        """تحذير عند استخدام أسماء طويلة جداً."""
        self.declare(RuleViolation(penalty=2))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R8: Excessively Long Name ({len(name)} chars)",
            "action": "NONE",
            "strategy": (
                f"المتغير '{name}' طويل جداً ({len(name)} حرف). "
                "حاول اختصاره مع الحفاظ على المعنى."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R9: Consecutive Underscores
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_consecutive_underscores=True))
    def rule_09_consecutive_underscores(self, name: str) -> None:
        """تحذير عند وجود شرطات سفلية متتالية في الاسم."""
        self.declare(RuleViolation(penalty=2))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R9: Consecutive Underscores in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الاسم '{name}' يحتوي على شرطات سفلية متتالية (__). "
                "استخدم شرطة سفلية واحدة فقط: my_func بدلاً من my__func."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R10: Shadowing Built-ins (مُغطى جزئياً بـ R1)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_shadowing_builtin=True))
    def rule_10_shadowing_builtin(self, name: str) -> None:
        """تحذير عند تغطية دالة مدمجة."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R10: Shadowing Built-in '{name}'",
            "action": "NONE",
            "strategy": (
                f"المتغير '{name}' يُغطي دالة/نوع مدمج (built-in). "
                "هذا قد يسبب أخطاء غير متوقعة عند محاولة استخدام الدالة الأصلية."
            ),
        })
