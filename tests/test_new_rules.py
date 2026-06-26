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
    code = """
def my_func():
    dict = {"a": 1} # misleading
    x = 5 # single letter
    temp = 10 # meaningless
    str_name = "test" # hungarian
    this_is_a_very_long_variable_name_that_exceeds_limits = 1
"""
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Misleading Name" in v for v in violations)
    assert any("Single Letter Variable" in v for v in violations)
    assert any("Meaningless Name" in v for v in violations)
    assert any("Hungarian Notation" in v for v in violations)
    assert any("Excessively Long Name" in v for v in violations)

def test_function_design():
    code = """
def long_func():
    a = 1
    b = 2
    c = 3
    d = 4
    e = 5
    f = 6
    g = 7
    h = 8
    i = 9
    j = 10
    k = 11
    if a == True:
        return 1
    if b == None:
        return 2
    return 3
"""
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Too Many Local Variables" in v for v in violations)
    assert any("Explicit Boolean Comparison" in v for v in violations)
    assert any("Explicit None Comparison" in v for v in violations)

def test_class_design():
    code = """
class MyData:
    def __init__(self):
        return 1
    
    def do_nothing(self):
        pass
"""
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Missing Class Docstring" in v for v in violations)
    assert any("__init__ returning a value" in v for v in violations)

def test_security_smells():
    code = """
password = "supersecretpassword123"

def do_eval():
    eval("1+1")
    print("test")
    global password
"""
    decisions = get_decisions_for_code(code)
    violations = [d["violation"] for d in decisions]
    assert any("Hardcoded Secret/Password" in v for v in violations)
    assert any("Use of eval() or exec()" in v for v in violations)
    assert any("Print Statement in Logic" in v for v in violations)
    assert any("Global Statement Used" in v for v in violations)
