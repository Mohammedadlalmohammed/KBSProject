import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class MissingTypeHintsRule:
    """
    قاعدة: غياب التلميحات النوعية (Missing Type Hints).
    المرجع: PEP 484 & Clean Code in Python.
    Type Annotations تجعل الكود أوضح وأكثر قابلية للفحص الاستاتيكي.
    """

    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, missing_type_hints=True))
    def rule_missing_type_hints(self, id: int, name: str) -> None:
        """تطبيق القاعدة عند غياب التلميحات النوعية عن المعاملات."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "Medium",
                "violation": "Missing Type Hints",
                "action": "NONE",
                "strategy": "يُنصح بإضافة Type Hints للمعاملات والمخرجات لجعل الكود Type-Safe.",
            }
        )
