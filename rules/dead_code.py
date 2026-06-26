from experta import MATCH, Rule

from core.facts import CodeFact, RuleViolation


class DeadCodeRule:
    """
    قاعدة: الكود الميت (Dead Code).
    المرجع: Clean Code.
    يجب التخلص من الدوال الفارغة أو غير المستخدمة.
    """

    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, is_empty=True))
    def rule_dead_code(self, id: int, name: str) -> None:
        """تطبيق القاعدة عند اكتشاف دوال فارغة تماماً."""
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
