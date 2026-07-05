import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST
from core.facts import CodeFact, RuleViolation


class DeadCodeRule:
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, is_empty=True))
    def rule_dead_code(self, id: int, name: str) -> None:
        self.declare(RuleViolation(penalty=10))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "Medium",
                "violation": "Dead Code (Empty Function)",
                "action": "REMOVE_NODE",
                "strategy": "الدالة فارغة ولا تؤدي غرضاً، يجب إزالتها لتنظيف الكود.",
            }
        )
