import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST
from core.facts import CodeFact, RuleViolation


class MultipleResponsibilitiesRule:
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, concerns_count=MATCH.concerns),
        TEST(lambda concerns: concerns > 2),
    )
    def rule_multiple_responsibilities(self, id: int, name: str, concerns: int) -> None:
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "Medium",
                "violation": f"Multiple Responsibilities ({concerns} distinct operations)",
                "action": "NONE",  # يتطلب تدخلاً بشرياً لاستخراج الدوال
                "strategy": "الدالة تقوم بمهام كثيرة جداً، استخدم Extract Method لفصلها لدوال صغيرة.",
            }
        )
