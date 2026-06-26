from experta import Rule, MATCH, TEST
from core.facts import CodeFact, RuleViolation

class DeepNestingRule:
    """
    قاعدة: التداخل العميق (Deep Nesting / Arrow Anti-Pattern).
    المرجع: Clean Code.
    ينصح بتجنب التداخل العميق باستخدام شروط الحماية (Guard Clauses).
    """
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, nesting_depth=MATCH.depth),
        TEST(lambda depth: depth > 3),
    )
    def rule_deep_nesting(self, id, name, depth):
        self.declare(RuleViolation(penalty=20))
        self.decisions.append({
            "node_id": id,
            "func_name": name,
            "level": "High",
            "violation": f"Deep Nesting (Depth: {depth})",
            "action": "APPLY_GUARD_CLAUSES",
            "strategy": "استخدام Guard Clauses للخروج المبكر من الدالة وتقليل التداخل.",
        })
