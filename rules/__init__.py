# ملف تجميعي لجميع قواعد الـ Clean Code
from .bare_except import BareExceptRule
from .class_design import ClassDesignRules
from .control_flow import ControlFlowRules
from .dead_code import DeadCodeRule
from .deep_nesting import DeepNestingRule
from .exception_handling import ExceptionHandlingRules
from .function_design import FunctionDesignRules
from .magic_numbers import MagicNumbersRule
from .missing_docstring import MissingDocstringRule
from .missing_type_hints import MissingTypeHintsRule
from .multiple_responsibilities import MultipleResponsibilitiesRule
from .mutable_defaults import MutableDefaultsRule
from .naming_conventions import NamingConventionsRules
from .pythonic_idioms import PythonicIdiomsRules
from .security_smells import SecurityAndSmellsRules
from .too_many_arguments import TooManyArgumentsRule

# قائمة يمكن استيرادها في المحرك الأساسي
__all__ = [
    "BareExceptRule",
    "ClassDesignRules",
    "ControlFlowRules",
    "DeadCodeRule",
    "DeepNestingRule",
    "ExceptionHandlingRules",
    "FunctionDesignRules",
    "MagicNumbersRule",
    "MissingDocstringRule",
    "MissingTypeHintsRule",
    "MultipleResponsibilitiesRule",
    "MutableDefaultsRule",
    "NamingConventionsRules",
    "PythonicIdiomsRules",
    "SecurityAndSmellsRules",
    "TooManyArgumentsRule",
]
