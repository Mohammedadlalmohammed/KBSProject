import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST
from core.facts import CodeFact, RuleViolation


class ExceptionHandlingRules:
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_bare_except=True))
    def rule_bare_except(self, name: str) -> None:
        self.declare(RuleViolation(penalty=20))
        self.decisions.append(
            {
                "func_name": name,
                "level": "High",
                "violation": "Bare Except (except:)",
                "action": "NONE",
                "strategy": "استخدام except: بدون تحديد الخطأ يوقف النظام بشكل خفي (حتى عن أخطاء KeyboardInterrupt). حدد الخطأ.",
            }
        )

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_broad_except=True))
    def rule_broad_except(self, name: str) -> None:
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "func_name": name,
                "level": "High",
                "violation": "Broad Exception (except Exception:)",
                "action": "NONE",
                "strategy": "تجنب اصطياد Exception العام. حدد الاستثناء بدقة (مثل ValueError أو KeyError).",
            }
        )

    @Rule(CodeFact(node_type="function", name=MATCH.name, has_except_pass=True))
    def rule_except_pass(self, name: str) -> None:
        self.declare(RuleViolation(penalty=25))
        self.decisions.append(
            {
                "func_name": name,
                "level": "Critical",
                "violation": "Silent Failure (except: pass)",
                "action": "NONE",
                "strategy": "اصطياد الخطأ وتجاهله بـ pass يخفي المشاكل. يجب على الأقل تسجيل الخطأ بـ logging.",
            }
        )
