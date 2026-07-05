import ast
from core import ASTFactExtractor
from counters import CounterRules
from rules.function_design import FunctionDesignRules
from rules.class_design import ClassDesignRules
from rules.complexity import ComplexityRules
from rules.naming import NamingRules
from rules.exceptions import ExceptionRules
from rules.pythonic import PythonicRules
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
    ASTFactExtractor
):
    pass

VIOLATION_TO_REFACTOR_MAP = {
    "tooManyArgs": "COMPRESS_ARGS",
    "mutableDefault": "FIX_MUTABLE_DEFAULTS",
    "bareExcept": "FIX_BARE_EXCEPT",
    "EmptyFunctionDef": "REMOVE_NODE",
    "noDocStringForFunction": "ADD_DOCSTRING",
    "noDocStringForClass": "ADD_DOCSTRING",
    "nonSnakeCaseFunction": "SNAKE_CASE_RENAME",
    "explicitComparison": "FIX_EXPLICIT_BOOL_COMPARE",
    "nesting_depth": "APPLY_GUARD_CLAUSES",
}

if __name__ == "__main__":
    engine = CleanCodeEngine()
    engine.reset()
    
    source_code = """
class MyClass:
    def __init__(self):
        self.x = 1

def BadNameFunction(a, b, c, d, e, f=[]):
    if a == True:
        if b == True:
            if c == True:
                if d == True:
                    if e == True:
                        print("deep")
    try:
        pass
    except:
        pass

def EmptyFunction():
    pass
"""
    # Create the AST tree and fact
    tree = ast.parse(source_code)
    engine.declare(Fact(sourceCode=source_code, tree=tree))
    engine.run()
    
    print("=== Violations Found ===")
    lineno_to_actions = {}
    for fact in engine.facts.values():
        if "action" in fact:
            action = fact["action"]
            lineno = fact.get("lineno", -1)
            print(f"Violation: {action} at line {lineno}")
            
            # Map violation to refactor action
            if action in VIOLATION_TO_REFACTOR_MAP:
                refactor_action = VIOLATION_TO_REFACTOR_MAP[action]
                lineno_to_actions.setdefault(lineno, []).append(refactor_action)

    print("\n=== Refactoring ===")
    print("Scheduled Refactoring Actions:", lineno_to_actions)
    
    transformer = CleanCodeTransformer(lineno_to_actions)
    refactored_tree = transformer.visit(tree)
    
    # Fix missing line numbers etc. after transformation
    ast.fix_missing_locations(refactored_tree)
    
    print("\n=== Refactored Code ===")
    try:
        print(ast.unparse(refactored_tree))
    except AttributeError:
        # Fallback for older python without ast.unparse (Python < 3.9)
        import astor
        print(astor.to_source(refactored_tree))

