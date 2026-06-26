import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class MutableDefaultsRule:
    """
    قاعدة: القيم الافتراضية القابلة للتعديل (Mutable Defaults).
    المرجع: Clean Code in Python (Mariano Anaya).
    استخدام قوائم أو قواميس كقيم افتراضية يسبب تسرب في الذاكرة ومشاركة الحالة.
    """

    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_mutable_default=True))
    def rule_mutable_defaults(self, id: int, name: str) -> None:
        """تطبيق القاعدة عند اكتشاف معاملات افتراضية قابلة للتعديل."""
        self.declare(RuleViolation(penalty=20))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "High",
                "violation": "Mutable Default Argument (e.g., list, dict)",
                "action": "FIX_MUTABLE_DEFAULTS",
                "strategy": "تم استبدال القيمة الافتراضية بـ None لمنع مشاركة الذاكرة عبر الاستدعاءات.",
            }
        )
