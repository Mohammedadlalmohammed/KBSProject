import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST
from core.facts import CodeFact, RuleViolation


class SecurityAndSmellsRules:
    @Rule(CodeFact(node_type="assignment", name=MATCH.name, has_hardcoded_secret=True))
    def rule_hardcoded_secret(self, name: str) -> None:
        self.declare(RuleViolation(penalty=30))
        self.decisions.append(
            {
                "func_name": f"Global/{name}",
                "level": "Critical",
                "violation": "Hardcoded Secret/Password",
                "action": "NONE",
                "strategy": f"تم اكتشاف كلمة مرور أو مفتاح سري مسجل كنص صريح في المتغير '{name}'. استخدم متغيرات البيئة (ENV).",
            }
        )

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_eval_exec=True))
    def rule_eval_exec(self, name: str) -> None:
        self.declare(RuleViolation(penalty=30))
        self.decisions.append(
            {
                "func_name": name,
                "level": "Critical",
                "violation": "Use of eval() or exec()",
                "action": "NONE",
                "strategy": "استخدام eval أو exec خطير جداً أمنياً وقد يؤدي إلى تنفيذ أوامر ضارة (RCE). تجنب استخدامها تماماً.",
            }
        )

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_print=True))
    def rule_print_in_prod(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append(
            {
                "func_name": name,
                "level": "Low",
                "violation": "Print Statement in Logic",
                "action": "NONE",
                "strategy": "يفضل استخدام مكتبة logging بدلاً من طباعة النصوص بـ print في كود الإنتاج.",
            }
        )

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_assert=True))
    def rule_assert_in_prod(self, name: str) -> None:
        self.declare(RuleViolation(penalty=5))
        self.decisions.append(
            {
                "func_name": name,
                "level": "Low",
                "violation": "Assert Statement in Logic",
                "action": "NONE",
                "strategy": "لا تستخدم assert للتحقق من صحة بيانات المستخدم، فهي تتوقف عند تشغيل Python بـ '-O'. ارمِ Exception بدلاً من ذلك.",
            }
        )

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_global=True))
    def rule_global_statement(self, name: str) -> None:
        self.declare(RuleViolation(penalty=10))
        self.decisions.append(
            {
                "func_name": name,
                "level": "Medium",
                "violation": "Global Statement Used",
                "action": "NONE",
                "strategy": "استخدام global يغير حالة البرنامج من داخل دالة، مما يصعب الاختبار وتتبع الأخطاء (Side Effects).",
            }
        )

    @Rule(CodeFact(node_type="module", name=MATCH.name, has_wildcard_imports=True))
    def rule_wildcard_imports(self, name: str) -> None:
        self.declare(RuleViolation(penalty=10))
        self.decisions.append(
            {
                "func_name": name,
                "level": "Medium",
                "violation": "Wildcard Import (from module import *)",
                "action": "NONE",
                "strategy": "تجنب الاستيراد بـ (*) لأنه يلوث مجال الأسماء (Namespace) ويجعل معرفة مصدر الدوال صعبة.",
            }
        )
