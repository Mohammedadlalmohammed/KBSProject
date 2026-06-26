import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class NamingConventionsRules:
    """
    مجموعة قواعد تتعلق بتسميات المتغيرات، الدوال، والكلاسات.
    (يحتوي على 10 قواعد)
    """

    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_misleading=True))
    def rule_misleading_name(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": "Misleading Name",
            "action": "NONE",
            "strategy": f"تجنب استخدام '{name}' كاسم لمتغير لأنه يشير إلى نوع بيانات مدمج أو مضلل.",
        })

    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_single_letter=True))
    def rule_single_letter_name(self, name: str) -> None:
        self.declare(RuleViolation(penalty=2))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Single Letter Variable",
            "action": "NONE",
            "strategy": f"المتغير '{name}' قصير جداً. يفضل استخدام اسم وصفي يعبر عن المعنى.",
        })

    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_meaningless=True))
    def rule_meaningless_name(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": "Meaningless Name",
            "action": "NONE",
            "strategy": f"المتغير '{name}' غير معبر عن محتواه (استخدم أسماء مثل user_data بدل data).",
        })

    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_hungarian=True))
    def rule_hungarian_notation(self, name: str) -> None:
        self.declare(RuleViolation(penalty=3))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Hungarian Notation",
            "action": "NONE",
            "strategy": f"تجنب إضافة النوع في اسم المتغير مثل '{name}' (Python تستخدم Type Hints بدلاً من ذلك).",
        })

    @Rule(CodeFact(node_type="variable", name=MATCH.name, is_too_long=True))
    def rule_too_long_name(self, name: str) -> None:
        self.declare(RuleViolation(penalty=2))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Excessively Long Name",
            "action": "NONE",
            "strategy": f"المتغير '{name}' طويل جداً. حاول اختصاره بدون فقدان المعنى.",
        })

    @Rule(CodeFact(node_type="function", name=MATCH.name, is_snake_case=False))
    def rule_non_snake_case_func(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": "Non-Snake_Case Function Name",
            "action": "NONE",
            "strategy": f"الدالة '{name}' لا تتبع نمط snake_case الموصى به في PEP 8.",
        })

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_consecutive_underscores=True))
    def rule_consecutive_underscores(self, name: str) -> None:
        self.declare(RuleViolation(penalty=2))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Consecutive Underscores",
            "action": "NONE",
            "strategy": f"الاسم '{name}' يحتوي على شرطات سفلية متتالية وهو غير محبذ في Python.",
        })
