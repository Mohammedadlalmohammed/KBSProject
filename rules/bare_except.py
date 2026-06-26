import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class BareExceptRule:
    """
    قاعدة: التقاط الأخطاء بدون نوع (Bare Excepts).
    المرجع: Clean Code in Python (PEP 8).
    يجب دائماً تحديد نوع الخطأ المستهدف لتجنب إخفاء أخطاء النظام (مثل KeyboardInterrupt).
    """

    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_bare_except=True))
    def rule_bare_except(self, id: int, name: str) -> None:
        """تطبيق القاعدة عند اكتشاف except بدون تحديد نوع الخطأ."""
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "level": "High",
                "violation": "Bare Except (except:)",
                "action": "FIX_BARE_EXCEPT",
                "strategy": "تم تحويل `except:` إلى `except Exception as e:` كحد أدنى.",
            }
        )
