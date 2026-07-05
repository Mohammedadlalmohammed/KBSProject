import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST
from core.facts import CodeFact, RuleViolation


class MissingDocstringRule:
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_docstring=False))
    def rule_missing_docstring(self, id: int, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "Low",
                "violation": "Missing Docstring",
                "action": "NONE",
                "strategy": "الدالة تفتقر إلى التوثيق. قم بإضافة Docstring يشرح الوظيفة الأساسية.",
            }
        )
