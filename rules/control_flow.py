import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class ControlFlowRules:
    """
    قواعد التحكم (Control Flow) وتداخل الشروط.
    """

    @Rule(CodeFact(node_type="function", name=MATCH.name, nesting_depth=MATCH.depth))
    def rule_deep_nesting(self, name: str, depth: int) -> None:
        if depth > 3:
            self.declare(RuleViolation(penalty=15))
            self.decisions.append({
                "func_name": name,
                "level": "High",
                "violation": f"Deep Nesting ({depth} levels)",
                "action": "NONE",
                "strategy": "تداخل الشروط/الحلقات عميق جداً. استخدم Guard Clauses للتقليل من التداخل.",
            })

    # يمكن إضافة بقية قواعد الـ control flow كخصائص في extractor
    # هنا ركزنا على Deep Nesting وهو من أهم مشاكل Clean Code
