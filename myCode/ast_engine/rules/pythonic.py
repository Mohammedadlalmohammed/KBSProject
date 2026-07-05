from experta import MATCH, Fact, Rule, NOT, TEST, OR

class PythonicRules:
    # R70: Print in Production
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="print"),
    )
    def detectPrint(self, lineno):
        self.declare(Fact(action="printInProduction", lineno=lineno))

    # R71: Assert in Production
    @Rule(
        Fact(node_type="Assert", lineno=MATCH.lineno),
    )
    def detectAssert(self, lineno):
        self.declare(Fact(action="assertInProduction", lineno=lineno))

    # R65: Global Statement
    @Rule(
        Fact(node_type="Global", lineno=MATCH.lineno),
    )
    def detectGlobal(self, lineno):
        self.declare(Fact(action="globalStatement", lineno=lineno))

    # R57: Type Comparison
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Name", parent=MATCH.callLine, id="type"),
    )
    def detectTypeComparison(self, lineno):
        self.declare(Fact(action="typeComparison", lineno=lineno))

    # R60: Unnecessary Pass
    @Rule(
        Fact(node_type=MATCH.node_type, lineno=MATCH.lineno, BodyCount=MATCH.bodyCount),
        TEST(lambda bodyCount: bodyCount > 1),
        Fact(node_type="Pass", parent=MATCH.lineno, lineno=MATCH.passLine),
    )
    def detectUnnecessaryPass(self, passLine):
        self.declare(Fact(action="unnecessaryPass", lineno=passLine))

    # R51: Range-Len Antipattern
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="range"),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.lenCallLine),
        Fact(node_type="Name", parent=MATCH.lenCallLine, id="len")
    )
    def detectRangeLen(self, lineno):
        self.declare(Fact(action="rangeLenAntipattern", lineno=lineno))

    # R55: String Concatenation In Loop
    @Rule(
        OR(Fact(node_type="For", lineno=MATCH.loopLine), Fact(node_type="While", lineno=MATCH.loopLine)),
        Fact(node_type="AugAssign", parent=MATCH.loopLine, lineno=MATCH.assignLine),
        Fact(node_type="Add", parent=MATCH.assignLine),
        # A bit loose: assumes any Add AugAssign in loop is a smell, since string concat is the main issue.
    )
    def detectStringConcatInLoop(self, assignLine):
        self.declare(Fact(action="stringConcatInLoop", lineno=assignLine))

    # R56: Old String Formatting (% or .format())
    @Rule(
        OR(
            # % formatting
            Fact(node_type="BinOp", lineno=MATCH.lineno, op="Mod", parent=MATCH.parentLine), # Wait, BinOp ops don't show up easily as separate nodes, let's use the parent relationship correctly.
        )
    )
    def placeholder(self): pass

    @Rule(
        Fact(node_type="BinOp", lineno=MATCH.lineno),
        Fact(node_type="Mod", parent=MATCH.lineno),
        Fact(node_type="Constant", type="str", parent=MATCH.lineno)
    )
    def detectOldFormattingMod(self, lineno):
        self.declare(Fact(action="oldStringFormatting", lineno=lineno))

    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Attribute", parent=MATCH.lineno, attr="format", lineno=MATCH.attrLine),
        Fact(node_type="Constant", type="str", parent=MATCH.attrLine)
    )
    def detectOldFormattingFormat(self, lineno):
        self.declare(Fact(action="oldStringFormatting", lineno=lineno))

    # R58: Assigned Lambda
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Lambda", parent=MATCH.lineno)
    )
    def detectAssignedLambda(self, lineno):
        self.declare(Fact(action="assignedLambda", lineno=lineno))

    # R54: Dict Keys Antipattern (for k in d.keys():)
    @Rule(
        Fact(node_type="For", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Attribute", parent=MATCH.callLine, attr="keys")
    )
    def detectDictKeysAntipattern(self, lineno):
        self.declare(Fact(action="dictKeysAntipattern", lineno=lineno))

    # R68: Eval/Exec Usage
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        TEST(lambda name: name in ["eval", "exec"])
    )
    def detectEvalExec(self, lineno):
        self.declare(Fact(action="evalExecUsage", lineno=lineno))

    # R64: sys.exit deep
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Attribute", parent=MATCH.lineno, attr="exit", lineno=MATCH.attrLine),
        Fact(node_type="Name", parent=MATCH.attrLine, id="sys")
    )
    def detectSysExit(self, lineno):
        self.declare(Fact(action="sysExitDeep", lineno=lineno))

    # R69: Dead Code
    # In pure AST, statements after return are siblings under the same block (body). 
    # This requires checking the block. We use an approximation: if a Return is followed by anything in a Body, but we don't have block indexes.
    # For now, we omit R69 or implement it heuristically if needed (complex with pure Experta facts without positional index).
    
    # R79: Float Exact Comparison
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        OR(Fact(node_type="Eq", parent=MATCH.lineno), Fact(node_type="NotEq", parent=MATCH.lineno)),
        Fact(node_type="Constant", type="float", parent=MATCH.lineno)
    )
    def detectFloatComparison(self, lineno):
        self.declare(Fact(action="floatExactComparison", lineno=lineno))
