import ast
import collections
# Workaround for experta in Python 3.10+
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping  # type: ignore
import pytest
from core.engine import CleanCodeExpertEngine
from core.extractor import ASTFactExtractor
from core.facts import CodeFact

def get_decisions_for_code(code: str) -> list[dict[str, str]]:
    
    tree = ast.parse(code)
    extractor = ASTFactExtractor()
    extractor.visit(tree)
    engine = CleanCodeExpertEngine()
    engine.reset()
    for fact in extractor.facts_list:
        engine.declare(CodeFact(**fact))
    engine.run()
    return engine.get_refactoring_decisions()

def test_clean_code_no_violations() -> None:
    code = 
    decisions = get_decisions_for_code(code)
    assert len(decisions) == 0

def test_missing_docstring_violation() -> None:
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert "Missing Docstring" in violations

def test_too_many_arguments_violation() -> None:
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions if "Too Many Parameters" in d["violation"]]
    assert len(violations) > 0

def test_magic_numbers_violation() -> None:
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions if "Magic Numbers Detected" in d["violation"]]
    assert len(violations) > 0

def test_mutable_defaults_violation() -> None:
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions if "Mutable Default Argument" in d["violation"]]
    assert len(violations) > 0
