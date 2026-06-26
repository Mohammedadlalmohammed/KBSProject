import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class FunctionDesignRules:
    """
    مجموعة قواعد تتعلق بتصميم الدوال (طولها، وسائطها، وتعقيدها).
    """

    @Rule(CodeFact(node_type="function", name=MATCH.name, returns_count=MATCH.c))
    def rule_too_many_returns(self, name: str, c: int) -> None:
        if c > 3:
            self.declare(RuleViolation(penalty=10))
            self.decisions.append({
                "func_name": name,
                "level": "Medium",
                "violation": f"Too Many Returns ({c} returns)",
                "action": "NONE",
                "strategy": "كثرة نقاط الخروج (returns) تعقد فهم الدالة. حاول توحيد نقطة الخروج أو تبسيط الشروط.",
            })

    @Rule(CodeFact(node_type="function", name=MATCH.name, body_length=MATCH.length))
    def rule_function_too_long(self, name: str, length: int) -> None:
        if length > 30:
            self.declare(RuleViolation(penalty=15))
            self.decisions.append({
                "func_name": name,
                "level": "High",
                "violation": f"Function Too Long ({length} lines)",
                "action": "NONE",
                "strategy": "الدالة طويلة جداً وتفعل الكثير. يفضل تقسيمها لدوال أصغر (Extract Method).",
            })

    @Rule(CodeFact(node_type="function", name=MATCH.name, local_vars_count=MATCH.c))
    def rule_too_many_local_vars(self, name: str, c: int) -> None:
        if c > 10:
            self.declare(RuleViolation(penalty=10))
            self.decisions.append({
                "func_name": name,
                "level": "Medium",
                "violation": f"Too Many Local Variables ({c} variables)",
                "action": "NONE",
                "strategy": "كثرة المتغيرات المحلية تشير إلى أن الدالة معقدة أو تحتفظ بحالة ضخمة.",
            })

    @Rule(CodeFact(node_type="function", name=MATCH.name, is_empty=True))
    def rule_empty_function(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Empty Function (pass only)",
            "action": "NONE",
            "strategy": "الدالة فارغة (تحتوي على pass فقط). إذا لم تكن في واجهة (Interface)، يُفضل إزالتها.",
        })

    @Rule(CodeFact(node_type="function", name=MATCH.name, unused_args_count=MATCH.c))
    def rule_unused_args(self, name: str, c: int) -> None:
        if c > 0:
            self.declare(RuleViolation(penalty=8))
            self.decisions.append({
                "func_name": name,
                "level": "Medium",
                "violation": f"Unused Arguments ({c} args)",
                "action": "NONE",
                "strategy": "هناك وسائط تُمرر للدالة لكن لا يتم استخدامها. يفضل إزالتها لتنظيف الكود.",
            })

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_bool_comp=True))
    def rule_bool_explicit_comp(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": "Explicit Boolean Comparison (e.g., x == True)",
            "action": "NONE",
            "strategy": "تجنب مقارنة البوليان بـ == True. استخدم `if x:` بدلاً من `if x == True:`.",
        })

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_none_comp=True))
    def rule_none_explicit_comp(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": "Explicit None Comparison (e.g., x == None)",
            "action": "NONE",
            "strategy": "لمقارنة None يجب استخدام `is None` أو `is not None` بدلاً من `==` أو `!=`.",
        })

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_dead_code=True))
    def rule_has_dead_code(self, name: str) -> None:
        self.declare(RuleViolation(penalty=10))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": "Dead Code Detected (code after return/break)",
            "action": "NONE",
            "strategy": "يوجد كود لن يتم تنفيذه أبدًا لأنه يأتي بعد return أو break أو continue.",
        })
