import ast
from core import ASTFactExtractor
from counters import CounterRules
from rules.function_design import FunctionDesignRules
from rules.class_design import ClassDesignRules
from rules.complexity import ComplexityRules
from rules.naming import NamingRules
from rules.exceptions import ExceptionRules
from rules.pythonic import PythonicRules
from rules.score import ScoreRules
from transformers import CleanCodeTransformer
from experta import Fact

class CleanCodeEngine(
    CounterRules,
    FunctionDesignRules,
    ClassDesignRules,
    ComplexityRules,
    NamingRules,
    ExceptionRules,
    PythonicRules,
    ScoreRules,
    ASTFactExtractor
):
    pass

# ═══════════════════════════════════════════════════════════════
#  Mapping: violation action -> transformer refactoring action
# ═══════════════════════════════════════════════════════════════
VIOLATION_TO_REFACTOR_MAP = {
    # Function Design
    "tooManyArgs":              "COMPRESS_ARGS",
    "mutableDefault":           "FIX_MUTABLE_DEFAULTS",
    "EmptyFunctionDef":         "REMOVE_NODE",
    "noDocStringForFunction":   "ADD_DOCSTRING",
    "noDocStringForClass":      "ADD_DOCSTRING",
    "nonSnakeCaseFunction":     "SNAKE_CASE_RENAME",

    # Complexity & Control Flow
    "explicitComparison":       "FIX_EXPLICIT_BOOL_COMPARE",
    "nesting_depth":            "APPLY_GUARD_CLAUSES",
    "lengthExplicitComparison": "FIX_LEN_CHECK",
    "notInOperator":            "FIX_NOT_IN",

    # Exception Handling
    "bareExcept":               "FIX_BARE_EXCEPT",

    # Pythonic Idioms
    "dictKeysAntipattern":      "FIX_DICT_KEYS",
    "rangeLenAntipattern":      "FIX_RANGE_LEN",
    "unnecessaryPass":          "REMOVE_UNNECESSARY_PASS",
    "assignedLambda":           "FIX_ASSIGNED_LAMBDA",
}

# Additional map for None comparisons (separate from bool)
NONE_COMPARE_ACTION = "FIX_NONE_COMPARE"

if __name__ == "__main__":
    import sys
    engine = CleanCodeEngine()
    engine.reset()

    if len(sys.argv) > 1:
        file_path = sys.argv[1]
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                source_code = f.read()
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            sys.exit(1)
    else:
        source_code = '''
import os
from sys import *

class my_class:
    data = []
    def __init__(self):
        return 1

    def no_self_arg():
        pass

def BadNameFunction(a, b, c, d, e, f=[]):
    """Already has docstring"""
    temp = 5
    str_name = "test"
    api_key = "super_secret_123"
    
    if a == True:
        if b == True:
            if c == True:
                if d == True:
                    if e == True:
                        print("deep")
                    else:
                        print("fdsa")
    
    if len(api_key) == 0:
        pass
    
    if a == None:
        pass

    if not a in [1, 2, 3]:
        pass

    for i in range(len(api_key)):
        pass

    for k in {}.keys():
        pass

    double = lambda x: x * 2

    eval("1+1")

    try:
        x = 1
    except:
        pass
    
    return True
    return False

class MyGoodClass:
    def method(self):
        actual_code = 1
        pass

def EmptyFunction():
    pass
'''

    tree = ast.parse(source_code)
    engine.declare(Fact(sourceCode=source_code, tree=tree))
    engine.run()
    print(engine.facts)

    # ─── Collect violations ───────────────────────────────────
    print("=" * 60)
    print("  VIOLATIONS FOUND")
    print("=" * 60)
    lineno_to_actions = {}
    for fact in engine.facts.values():
        if "action" in fact:
            action = fact["action"]
            lineno = fact.get("lineno", -1)
            print(f"  [{lineno:3d}] {action}")

            # Map violation to refactor action
            if action in VIOLATION_TO_REFACTOR_MAP:
                refactor_action = VIOLATION_TO_REFACTOR_MAP[action]
                lineno_to_actions.setdefault(lineno, []).append(refactor_action)

    # ─── Show Clean Code Score ───────────────────────────────
    clean_code_score = 100
    for fact in engine.facts.values():
        if "clean_code_score" in fact:
            clean_code_score = fact["clean_code_score"]
            break
    print()
    print("=" * 60)
    print(f"  CLEAN CODE SCORE: {clean_code_score}/100")
    print("=" * 60)

    # ─── Show scheduled refactorings ──────────────────────────
    print()
    print("=" * 60)
    print("  SCHEDULED REFACTORINGS")
    print("=" * 60)
    for lineno, actions in sorted(lineno_to_actions.items()):
        print(f"  Line {lineno}: {', '.join(actions)}")

    # ─── Apply transformer ────────────────────────────────────
    transformer = CleanCodeTransformer(lineno_to_actions)
    refactored_tree = transformer.visit(tree)
    ast.fix_missing_locations(refactored_tree)

    # ─── Output refactored code ───────────────────────────────
    print()
    print("=" * 60)
    print("  REFACTORED CODE")
    print("=" * 60)
    print(ast.unparse(refactored_tree))
