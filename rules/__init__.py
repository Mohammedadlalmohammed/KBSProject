# ملف تجميعي لجميع قواعد الـ Clean Code
from .bare_except import BareExceptRule
from .dead_code import DeadCodeRule
from .deep_nesting import DeepNestingRule
from .magic_numbers import MagicNumbersRule
from .missing_docstring import MissingDocstringRule
from .missing_type_hints import MissingTypeHintsRule
from .multiple_responsibilities import MultipleResponsibilitiesRule
from .mutable_defaults import MutableDefaultsRule
from .too_many_arguments import TooManyArgumentsRule

# قائمة يمكن استيرادها في المحرك الأساسي
__all__ = [
    "BareExceptRule",
    "DeadCodeRule",
    "DeepNestingRule",
    "MagicNumbersRule",
    "MissingDocstringRule",
    "MissingTypeHintsRule",
    "MultipleResponsibilitiesRule",
    "MutableDefaultsRule",
    "TooManyArgumentsRule",
]
