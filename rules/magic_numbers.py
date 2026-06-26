from experta import MATCH, Rule

from core.facts import CodeFact, RuleViolation


class MagicNumbersRule:
    """
    قاعدة: الأرقام السحرية (Magic Numbers).
    المرجع: Clean Code.
    استخدام أرقام مبهمة (عدا 0 و 1) يعتبر ممارسة سيئة، يجب استخدام ثوابت مسماة.
    """

    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_magic_numbers=True))
    def rule_magic_numbers(self, id: int, name: str) -> None:
        """تطبيق القاعدة عند اكتشاف أرقام مبهمة."""
        self.declare(RuleViolation(penalty=10))
        self.decisions.append({
            "node_id": id,
            "func_name": name,
            "level": "Medium",
            "violation": "Magic Numbers Detected",
            "action": "NONE",
            "strategy": "يوجد أرقام مبهمة في الكود. يُنصح باستبدالها بـ Named Constants.",
        })
