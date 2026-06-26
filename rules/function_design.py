"""
قواعد تصميم الدوال (Function Design) - 10 قواعد.
R11: Too Many Arguments  |  R12: Too Many Returns
R13: Function Too Long  |  R14: Too Many Local Variables
R15: Boolean Trap  |  R16: Unused Arguments
R17: Empty Function  |  R18: Missing Docstring
R19: Missing Parameter Type Hints  |  R20: Missing Return Type Hint
"""
import collections
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping

from experta import MATCH, TEST, Rule

from core.facts import CodeFact, RuleViolation


class FunctionDesignRules:
    """
    مجموعة قواعد تتعلق بتصميم الدوال: طولها، وسائطها، تعقيدها، وتوثيقها.
    تحتوي على 10 قواعد (R11 إلى R20).
    """

    # ───────────────────────────────────────────────────────────
    #  R11: Too Many Arguments (> 4)
    # ───────────────────────────────────────────────────────────
    @Rule(
        CodeFact(node_type="function", name=MATCH.name, args_count=MATCH.c),
        TEST(lambda c: c > 4),
    )
    def rule_11_too_many_args(self, name: str, c: int) -> None:
        """تحذير عند تجاوز عدد وسائط الدالة 4 وسائط."""
        self.declare(RuleViolation(penalty=15))
        self.decisions.append({
            "func_name": name,
            "level": "High",
            "violation": f"R11: Too Many Arguments ({c} args)",
            "action": "COMPRESS_ARGS",
            "strategy": (
                f"الدالة '{name}' تحتوي على {c} وسائط. "
                "يُنصح باستخدام Parameter Object أو تقسيم الدالة لتقليل الوسائط."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R12: Too Many Returns (> 3)
    # ───────────────────────────────────────────────────────────
    @Rule(
        CodeFact(node_type="function", name=MATCH.name, returns_count=MATCH.c),
        TEST(lambda c: c > 3),
    )
    def rule_12_too_many_returns(self, name: str, c: int) -> None:
        """تحذير عند وجود أكثر من 3 نقاط خروج (return)."""
        self.declare(RuleViolation(penalty=10))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R12: Too Many Returns ({c} returns)",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تحتوي على {c} تعليمات return. "
                "كثرة نقاط الخروج تصعّب التتبع. حاول توحيد نقطة الخروج أو استخدام Guard Clauses."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R13: Function Too Long (> 30 سطراً)
    # ───────────────────────────────────────────────────────────
    @Rule(
        CodeFact(node_type="function", name=MATCH.name, body_length=MATCH.length),
        TEST(lambda length: length > 30),
    )
    def rule_13_function_too_long(self, name: str, length: int) -> None:
        """تحذير عند تجاوز الدالة 30 سطراً."""
        self.declare(RuleViolation(penalty=15))
        self.decisions.append({
            "func_name": name,
            "level": "High",
            "violation": f"R13: Function Too Long ({length} lines)",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' طويلة ({length} سطر). "
                "يُنصح بتقسيمها إلى دوال أصغر باستخدام Extract Method. "
                "الدالة المثالية يجب ألا تتجاوز 20-30 سطراً."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R14: Too Many Local Variables (> 10)
    # ───────────────────────────────────────────────────────────
    @Rule(
        CodeFact(node_type="function", name=MATCH.name, local_vars_count=MATCH.c),
        TEST(lambda c: c > 10),
    )
    def rule_14_too_many_local_vars(self, name: str, c: int) -> None:
        """تحذير عند تجاوز عدد المتغيرات المحلية 10."""
        self.declare(RuleViolation(penalty=10))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R14: Too Many Local Variables ({c} vars)",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تحتوي على {c} متغير محلي. "
                "هذا يشير إلى أن الدالة معقدة جداً ويُنصح بتقسيمها."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R15: Boolean Trap (True/False كـ positional args)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_boolean_trap=True))
    def rule_15_boolean_trap(self, name: str) -> None:
        """تحذير عند تمرير True/False كوسائط موضعية."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R15: Boolean Trap in '{name}'",
            "action": "NONE",
            "strategy": (
                "تمرير True/False كوسائط موضعية يُصعّب فهم الكود. "
                "استخدم keyword arguments بدلاً من ذلك: func(verbose=True) بدل func(True)."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R16: Unused Arguments
    # ───────────────────────────────────────────────────────────
    @Rule(
        CodeFact(node_type="function", name=MATCH.name, unused_args_count=MATCH.c),
        TEST(lambda c: c > 0),
    )
    def rule_16_unused_args(self, name: str, c: int) -> None:
        """تحذير عند وجود وسائط غير مستخدمة."""
        self.declare(RuleViolation(penalty=8))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R16: Unused Arguments ({c} unused)",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تحتوي على {c} وسيط غير مستخدم. "
                "أزل الوسائط غير المطلوبة أو ابدأ اسمها بـ _ إذا كانت مطلوبة للتوقيع."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R17: Empty Function (pass only)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, is_empty=True))
    def rule_17_empty_function(self, name: str) -> None:
        """تحذير عند وجود دالة فارغة."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R17: Empty Function '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' فارغة (تحتوي على pass أو docstring فقط). "
                "إذا لم تكن في واجهة (Interface/Protocol)، يُفضل إزالتها أو تنفيذها."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R18: Missing Docstring
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_docstring=False))
    def rule_18_missing_docstring(self, name: str) -> None:
        """تحذير عند غياب التوثيق (Docstring)."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R18: Missing Docstring in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تفتقر إلى التوثيق (Docstring). "
                "أضف وصفاً يشرح ماذا تفعل الدالة، ما مدخلاتها، وما مخرجاتها."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R19+R20: Missing Type Hints
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, missing_type_hints=True))
    def rule_19_missing_type_hints(self, name: str) -> None:
        """تحذير عند غياب Type Hints للمعاملات أو القيمة المعادة."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R19/R20: Missing Type Hints in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تفتقر إلى تلميحات الأنواع (Type Hints). "
                "أضف أنواع المعاملات والقيمة المعادة: def func(x: int) -> str:"
            ),
        })
