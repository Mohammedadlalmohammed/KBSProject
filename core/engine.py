from rules import MissingTypeHintsRule
from rules import MissingDocstringRule
from rules import BareExceptRule
from rules import MutableDefaultsRule
from rules import MultipleResponsibilitiesRule
from rules import MagicNumbersRule
from rules import DeadCodeRule
from rules import DeepNestingRule
from rules.too_many_arguments import TooManyArgumentsRule
from experta import KnowledgeEngine, Rule, MATCH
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
    def __init__(self):
        super().__init__()
        self.decisions = []
        self.score = 100  # التقييم المبدئي قبل الخصم

    @Rule(RuleViolation(penalty=MATCH.p))
    def calculate_score(self, p):
        """قاعدة عامة: عند اكتشاف انتهاك، يتم خصم النقاط من التقييم النهائي."""
        self.score -= p

    def get_refactoring_decisions(self):
        return self.decisions
