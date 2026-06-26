import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class ClassDesignRules:
    """
    مجموعة قواعد تتعلق بتصميم الفئات (Classes) في الـ Object Oriented Programming.
    """

    @Rule(CodeFact(node_type="class", name=MATCH.name, has_docstring=False))
    def rule_missing_class_docstring(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Missing Class Docstring",
            "action": "NONE",
            "strategy": f"الفئة '{name}' تفتقر إلى التوثيق (Docstring) لشرح وظيفتها.",
        })

    @Rule(CodeFact(node_type="class", name=MATCH.name, is_god_class=True))
    def rule_god_class(self, name: str) -> None:
        self.declare(RuleViolation(penalty=25))
        self.decisions.append({
            "func_name": name,
            "level": "High",
            "violation": "God Class (Too Many Methods)",
            "action": "NONE",
            "strategy": f"الفئة '{name}' تفعل الكثير من الأشياء (تنتهك SRP). يجب تقسيمها إلى فئات أصغر.",
        })

    @Rule(CodeFact(node_type="class", name=MATCH.name, is_data_only=True))
    def rule_data_only_class(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Data-Only Class (Fewer than 2 methods)",
            "action": "NONE",
            "strategy": f"الفئة '{name}' تفتقر للسلوك (Methods). يُفضل استخدام @dataclass أو NamedTuple.",
        })

    @Rule(CodeFact(node_type="class", name=MATCH.name, has_init=False))
    def rule_missing_init(self, name: str) -> None:
        # يمكن التغاضي عنها في الكلاسات البسيطة، لكنها تعتبر ملاحظة
        self.declare(RuleViolation(penalty=2))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Missing __init__ method",
            "action": "NONE",
            "strategy": f"الفئة '{name}' لا تمتلك دالة مُهيئ __init__ لتهيئة حالتها الأولية.",
        })

    @Rule(CodeFact(node_type="class", name=MATCH.name, has_mutable_class_attr=True))
    def rule_mutable_class_attr(self, name: str) -> None:
        self.declare(RuleViolation(penalty=20))
        self.decisions.append({
            "func_name": name,
            "level": "High",
            "violation": "Mutable Class Attribute",
            "action": "NONE",
            "strategy": f"تجنب استخدام قوائم/قواميس كمتغيرات فئة لأنها ستتشارك بين جميع كائنات '{name}'.",
        })

    @Rule(CodeFact(node_type="function", name="__init__", init_returns_value=True))
    def rule_init_returning_value(self) -> None:
        self.declare(RuleViolation(penalty=15))
        self.decisions.append({
            "func_name": "__init__",
            "level": "High",
            "violation": "__init__ returning a value",
            "action": "NONE",
            "strategy": "دالة __init__ يجب أن تعيد None دائمًا (بدون تعليمة return لقيمة).",
        })
