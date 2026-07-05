import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST
from core.facts import CodeFact, RuleViolation


class MagicNumbersRule:
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_magic_numbers=True))
    def rule_magic_numbers(self, id: int, name: str) -> None:
        self.declare(RuleViolation(penalty=10))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "Medium",
                "violation": "Magic Numbers Detected",
                "action": "NONE",
                "strategy": "يوجد أرقام مبهمة في الكود. يُنصح باستبدالها بـ Named Constants.",
            }
        )
