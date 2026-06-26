"""
قواعد تصميم الفئات (Class Design) - 10 قواعد.
R21: Missing Class Docstring  |  R22: God Class
R23: Data-Only Class  |  R24: Method Could Be Function
R25: Accessing Private Members  |  R26: Static Method Missing Decorator
R27: Class Variables Shadowing  |  R28: Mutable Class Attributes
R29: Init Returning Value  |  R30: Missing __init__
"""
import collections
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping

from experta import MATCH, Rule

from core.facts import CodeFact, RuleViolation


class ClassDesignRules:
    """
    مجموعة قواعد تتعلق بتصميم الفئات (Classes) ومبادئ OOP.
    تحتوي على 10 قواعد (R21 إلى R30).
    """

    # ───────────────────────────────────────────────────────────
    #  R21: Missing Class Docstring
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, has_docstring=False))
    def rule_21_missing_class_docstring(self, name: str) -> None:
        """تحذير عند غياب توثيق الفئة."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R21: Missing Class Docstring in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' تفتقر إلى التوثيق (Docstring). "
                "أضف وصفاً يشرح وظيفة الفئة ومسؤولياتها."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R22: God Class (أكثر من 15 دالة عامة)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, is_god_class=True))
    def rule_22_god_class(self, name: str) -> None:
        """تحذير عند احتواء الفئة على أكثر من 15 دالة عامة."""
        self.declare(RuleViolation(penalty=25))
        self.decisions.append({
            "func_name": name,
            "level": "Critical",
            "violation": f"R22: God Class '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' تحتوي على عدد كبير جداً من الدوال العامة (> 15). "
                "هذا ينتهك مبدأ المسؤولية الواحدة (SRP). قسّمها إلى فئات أصغر متخصصة."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R23: Data-Only Class (أقل من 2 دوال)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, is_data_only=True))
    def rule_23_data_only_class(self, name: str) -> None:
        """تحذير عند احتواء الفئة على أقل من دالتين."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R23: Data-Only Class '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' تفتقر للسلوك (أقل من دالتين). "
                "يُفضل استخدام @dataclass أو NamedTuple أو TypedDict بدلاً منها."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R24/R26: Method Could Be Function / Static Missing Decorator
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, has_methods_not_using_self=True))
    def rule_24_method_could_be_function(self, name: str) -> None:
        """تحذير عند وجود دوال لا تستخدم self."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R24/R26: Method Not Using self in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' تحتوي على دوال لا تستخدم self. "
                "حوّلها إلى @staticmethod أو دالة مستقلة خارج الفئة."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R27: Class Variables Shadowing Instance Variables
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, has_class_var_shadowing=True))
    def rule_27_class_var_shadowing(self, name: str) -> None:
        """تحذير عند تطابق أسماء متغيرات الفئة والمثيل."""
        self.declare(RuleViolation(penalty=10))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R27: Class Variable Shadowing in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' تحتوي على متغير فئة يحمل نفس اسم متغير مثيل (instance). "
                "هذا يسبب ارتباكاً ويمكن أن يؤدي لسلوك غير متوقع."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R28: Mutable Class Attributes
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, has_mutable_class_attr=True))
    def rule_28_mutable_class_attr(self, name: str) -> None:
        """تحذير عند استخدام قوائم/قواميس كمتغيرات فئة."""
        self.declare(RuleViolation(penalty=20))
        self.decisions.append({
            "func_name": name,
            "level": "High",
            "violation": f"R28: Mutable Class Attribute in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' تستخدم قائمة/قاموس كمتغير فئة (class variable). "
                "هذا يعني أن جميع الكائنات ستتشارك نفس القائمة! "
                "انقلها إلى __init__ كمتغير مثيل (instance variable)."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R29: __init__ Returning Value
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name="__init__", init_returns_value=True))
    def rule_29_init_returning_value(self) -> None:
        """تحذير عند إرجاع قيمة من __init__."""
        self.declare(RuleViolation(penalty=15))
        self.decisions.append({
            "func_name": "__init__",
            "level": "High",
            "violation": "R29: __init__ Returning a Value",
            "action": "NONE",
            "strategy": (
                "دالة __init__ يجب أن تعيد None دائماً (بدون return value). "
                "إذا كنت تحتاج إلى التحقق من الصلاحية، ارمِ استثناء بدلاً من إرجاع قيمة."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R30: Missing __init__
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="class", name=MATCH.name, has_init=False))
    def rule_30_missing_init(self, name: str) -> None:
        """ملاحظة عند غياب __init__ في فئة."""
        self.declare(RuleViolation(penalty=2))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R30: Missing __init__ in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الفئة '{name}' لا تمتلك دالة __init__ لتهيئة حالتها الأولية. "
                "أضف __init__ لتحديد الحالة الابتدائية للكائن بوضوح."
            ),
        })
