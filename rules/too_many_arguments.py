import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST
from core.facts import CodeFact, RuleViolation


class TooManyArgumentsRule:
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, args_count=MATCH.c),
        TEST(lambda c: c > 4),
    )
    def rule_too_many_args(self, id: int, name: str, c: int) -> None:
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "High",
                "violation": f"Too Many Parameters ({c} parameters)",
                "action": "COMPRESS_ARGS",
                "strategy": "استخدام كائن موحد (Parameter Object) لتقليل عدد الوسائط.",
            }
        )
