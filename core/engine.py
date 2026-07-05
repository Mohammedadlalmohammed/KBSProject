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
    def __init__(self) -> None:
        super().__init__()
        self.decisions: List[Dict[str, Any]] = []
        self.score: int = 100  # التقييم المبدئي قبل الخصم

    @Rule(RuleViolation(penalty=MATCH.p))
    def calculate_score(self, p: int) -> None:
        self.score -= p

    def get_refactoring_decisions(self) -> List[Dict[str, Any]]:
        return self.decisions
