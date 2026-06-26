# ملف تجميعي لجميع قواعد الـ Clean Code
from .too_many_arguments import TooManyArgumentsRule
from .deep_nesting import DeepNestingRule
from .dead_code import DeadCodeRule
from .magic_numbers import MagicNumbersRule
from .multiple_responsibilities import MultipleResponsibilitiesRule
from .mutable_defaults import MutableDefaultsRule
from .bare_except import BareExceptRule
from .missing_docstring import MissingDocstringRule
from .missing_type_hints import MissingTypeHintsRule

# قائمة يمكن استيرادها في المحرك الأساسي
__all__ = [
    "TooManyArgumentsRule",
    "DeepNestingRule",
    "DeadCodeRule",
    "MagicNumbersRule",
    "MultipleResponsibilitiesRule",
    "MutableDefaultsRule",
    "BareExceptRule",
    "MissingDocstringRule",
    "MissingTypeHintsRule"
]
