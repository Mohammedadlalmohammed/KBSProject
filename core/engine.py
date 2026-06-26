from typing import Any, Dict, List

from experta import MATCH, KnowledgeEngine, Rule

from rules import (
    BareExceptRule,
    DeadCodeRule,
    DeepNestingRule,
    MagicNumbersRule,
    MissingDocstringRule,
    MissingTypeHintsRule,
    MultipleResponsibilitiesRule,
    MutableDefaultsRule,
)
from rules.too_many_arguments import TooManyArgumentsRule

from .facts import RuleViolation

class CleanCodeExpertEngine(
    KnowledgeEngine,
    TooManyArgumentsRule,
    DeepNestingRule,
    DeadCodeRule,
    MagicNumbersRule,
    MultipleResponsibilitiesRule,
    MutableDefaultsRule,
    BareExceptRule,
    MissingDocstringRule,
    MissingTypeHintsRule
):
    """
    محرك النظام الخبير (Expert System Engine).
    يقوم بالوراثة المتعددة (Mixins) من جميع قواعد الـ Clean Code المنفصلة.
    يستقبل الحقائق من الـ Extractor، يقوم بتشغيل القواعد المتطابقة، 
    ثم يحتفظ بالقرارات وقيمة التقييم النهائي.
    """
    def __init__(self) -> None:
        """تهيئة محرك النظام الخبير والقيم الافتراضية."""
        super().__init__()
        self.decisions: List[Dict[str, Any]] = []
        self.score: int = 100  # التقييم المبدئي قبل الخصم

    @Rule(RuleViolation(penalty=MATCH.p))
    def calculate_score(self, p: int) -> None:
        """
        قاعدة عامة: عند اكتشاف انتهاك، يتم خصم النقاط من التقييم النهائي.

        :param p: النقاط المخصومة
        """
        self.score -= p

    def get_refactoring_decisions(self) -> List[Dict[str, Any]]:
        """
        استرجاع القرارات التي تم اتخاذها أثناء التشغيل.

        :return: قائمة بقرارات إعادة الهيكلة
        """
        return self.decisions
