import pytest
from core.engine import CleanCodeExpertEngine
from core.extractor import ASTFactExtractor
import ast
def get_decisions_for_code(code_str: str) -> list:
    tree = ast.parse(code_str)
    extractor = ASTFactExtractor()
    extractor.visit(tree)
    
    engine = CleanCodeExpertEngine()
    engine.reset()
    for fact in extractor.facts_list:
        engine.declare(fact)
        
    engine.run()
    return engine.get_refactoring_decisions()
def test_naming_conventions():
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Misleading Name" in v for v in violations)
    assert any("Single Letter Variable" in v for v in violations)
    assert any("Meaningless Name" in v for v in violations)
    assert any("Hungarian Notation" in v for v in violations)
    assert any("Excessively Long Name" in v for v in violations)
def test_function_design():
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Too Many Local Variables" in v for v in violations)
    assert any("Explicit Boolean Comparison" in v for v in violations)
    assert any("Explicit None Comparison" in v for v in violations)
def test_class_design():
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Missing Class Docstring" in v for v in violations)
    assert any("__init__ returning a value" in v for v in violations)
def test_security_smells():
    code = 
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Hardcoded Secret/Password" in v for v in violations)
    assert any("Use of eval() or exec()" in v for v in violations)
    assert any("Print Statement in Logic" in v for v in violations)
    assert any("Global Statement Used" in v for v in violations)
