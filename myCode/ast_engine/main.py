from core import ASTFactExtractor
from counters import CounterRules
from rules.function_design import FunctionDesignRules
from rules.class_design import ClassDesignRules
from rules.complexity import ComplexityRules
from rules.naming import NamingRules
from rules.exceptions import ExceptionRules
from rules.pythonic import PythonicRules

class CleanCodeEngine(
    CounterRules,
    FunctionDesignRules,
    ClassDesignRules,
    ComplexityRules,
    NamingRules,
    ExceptionRules,
    PythonicRules,
    ASTFactExtractor
):
    pass

if __name__ == "__main__":
    engine = CleanCodeEngine()
    engine.reset()
    
    source_code = """
import os
from sys import *

def my_func(a, b, c, d, e):
    x = 1
    y = 2
    z = 3
    w = 4
    m = 5
    n = 6
    o = 7
    p = 8
    q = 9
    r = 10
    s = 11
    print("In production")
    api_key = "12345"
    if len(api_key) == 0:
        pass
    if not api_key in ["a", "b"]:
        pass
    for i in range(len(api_key)):
        pass
    eval("1+1")
    try:
        pass
    except:
        pass
    return True
    return False
    return None
    return 1
    return 2

class my_class:
    def __init__(self):
        return 1

    def no_self_arg():
        pass
"""
    from experta import Fact
    engine.declare(Fact(sourceCode=source_code))
    engine.run()
    
    # Print violations found
    print("=== Violations Found ===")
    for fact in engine.facts.values():
        if "action" in fact:
            print(f"Violation: {fact['action']} at line {fact.get('lineno', 'unknown')}")

