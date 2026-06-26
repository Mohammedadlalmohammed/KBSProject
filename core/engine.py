from typing import Any, Dict, List

import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST


from rules import (
    BareExceptRule,
    ClassDesignRules,
    ControlFlowRules,
    DeadCodeRule,
    DeepNestingRule,
    ExceptionHandlingRules,
    FunctionDesignRules,
    MagicNumbersRule,
    MissingDocstringRule,
    MissingTypeHintsRule,
    MultipleResponsibilitiesRule,
    MutableDefaultsRule,
    NamingConventionsRules,
    PythonicIdiomsRules,
    SecurityAndSmellsRules,
    TooManyArgumentsRule,
)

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
    MissingTypeHintsRule,
    NamingConventionsRules,
    FunctionDesignRules,
    ClassDesignRules,
    ControlFlowRules,
    ExceptionHandlingRules,
    PythonicIdiomsRules,
    SecurityAndSmellsRules,
):
    """
    محرك النظام الخبير (Expert System Engine).
    يقوم بالوراثة المتعددة (Mixins) من جميع قواعد الـ Clean Code القديمة والجديدة.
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
