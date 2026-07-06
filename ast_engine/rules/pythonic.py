from experta import MATCH, Fact, Rule, NOT, TEST, OR

CONCERN_KEYWORDS = (
    "validate", "save", "send", "email", "update", "archive",
    "notify", "create", "process", "delete", "log", "cache",
    "parse", "render", "fetch",
)

class PythonicRules:
    # ─── R70: Print in Production ─────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="print"),
    )
    def detectPrint(self, lineno):
        self.declare(Fact(action="printInProduction", lineno=lineno, penalty=5))

    # ─── R71: Assert in Production ────────────────────────────
    @Rule(
        Fact(node_type="Assert", lineno=MATCH.lineno),
    )
    def detectAssert(self, lineno):
        self.declare(Fact(action="assertInProduction", lineno=lineno, penalty=5))

    # ─── R65: Global Statement ────────────────────────────────
    @Rule(
        Fact(node_type="Global", lineno=MATCH.lineno),
    )
    def detectGlobal(self, lineno):
        self.declare(Fact(action="globalStatement", lineno=lineno, penalty=10))

    # ─── R57: Type Comparison ─────────────────────────────────
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Name", parent=MATCH.callLine, id="type"),
    )
    def detectTypeComparison(self, lineno):
        self.declare(Fact(action="typeComparison", lineno=lineno, penalty=5))

    # ─── R60: Unnecessary Pass ────────────────────────────────
    @Rule(
        Fact(node_type=MATCH.node_type, lineno=MATCH.lineno, BodyCount=MATCH.bodyCount),
        TEST(lambda bodyCount: bodyCount > 1),
        Fact(node_type="Pass", parent=MATCH.lineno, lineno=MATCH.passLine),
    )
    def detectUnnecessaryPass(self, passLine):
        self.declare(Fact(action="unnecessaryPass", lineno=passLine, penalty=5))

    # ─── R51: Range-Len Antipattern ───────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="range"),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.lenCallLine),
        Fact(node_type="Name", parent=MATCH.lenCallLine, id="len")
    )
    def detectRangeLen(self, lineno):
        self.declare(Fact(action="rangeLenAntipattern", lineno=lineno, penalty=5))

    # ─── R55: String Concatenation In Loop ────────────────────
    @Rule(
        OR(Fact(node_type="For", lineno=MATCH.loopLine), Fact(node_type="While", lineno=MATCH.loopLine)),
        Fact(node_type="AugAssign", parent=MATCH.loopLine, lineno=MATCH.assignLine),
        Fact(node_type="Add", parent=MATCH.assignLine),
    )
    def detectStringConcatInLoop(self, assignLine):
        self.declare(Fact(action="stringConcatInLoop", lineno=assignLine, penalty=10))

    # ─── R56: Old String Formatting (% formatting) ───────────
    @Rule(
        Fact(node_type="BinOp", lineno=MATCH.lineno),
        Fact(node_type="Mod", parent=MATCH.lineno),
        Fact(node_type="Constant", type="str", parent=MATCH.lineno)
    )
    def detectOldFormattingMod(self, lineno):
        self.declare(Fact(action="oldStringFormatting", lineno=lineno, penalty=5))

    # ─── R56: Old String Formatting (.format()) ──────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Attribute", parent=MATCH.lineno, attr="format", lineno=MATCH.attrLine),
        Fact(node_type="Constant", type="str", parent=MATCH.attrLine)
    )
    def detectOldFormattingFormat(self, lineno):
        self.declare(Fact(action="oldStringFormatting", lineno=lineno, penalty=5))

    # ─── R58: Assigned Lambda ─────────────────────────────────
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Lambda", parent=MATCH.lineno)
    )
    def detectAssignedLambda(self, lineno):
        self.declare(Fact(action="assignedLambda", lineno=lineno, penalty=5))

    # ─── R54: Dict Keys Antipattern ───────────────────────────
    @Rule(
        Fact(node_type="For", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Attribute", parent=MATCH.callLine, attr="keys")
    )
    def detectDictKeysAntipattern(self, lineno):
        self.declare(Fact(action="dictKeysAntipattern", lineno=lineno, penalty=5))

    # ─── R68: Eval/Exec Usage ─────────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        TEST(lambda name: name in ["eval", "exec"])
    )
    def detectEvalExec(self, lineno):
        self.declare(Fact(action="evalExecUsage", lineno=lineno, penalty=10))

    # ─── R64: sys.exit deep ──────────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Attribute", parent=MATCH.lineno, attr="exit", lineno=MATCH.attrLine),
        Fact(node_type="Name", parent=MATCH.attrLine, id="sys")
    )
    def detectSysExit(self, lineno):
        self.declare(Fact(action="sysExitDeep", lineno=lineno, penalty=10))

    # ─── R79: Float Exact Comparison ──────────────────────────
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        OR(Fact(node_type="Eq", parent=MATCH.lineno), Fact(node_type="NotEq", parent=MATCH.lineno)),
        Fact(node_type="Constant", type="float", parent=MATCH.lineno)
    )
    def detectFloatComparison(self, lineno):
        self.declare(Fact(action="floatExactComparison", lineno=lineno, penalty=5))

    # ─── R75: Open Without With ───────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="open"),
        Fact(node_type="Assign", lineno=MATCH.assignLine),
        Fact(node_type="Call", parent=MATCH.assignLine, lineno=MATCH.lineno),
    )
    def detectOpenWithoutWith(self, assignLine):
        self.declare(Fact(action="openWithoutWith", lineno=assignLine, penalty=10))

    # ─── R59: Duplicate Dict Keys ─────────────────────────────
    # Detection: Two Constant keys with same value in the same Dict
    @Rule(
        Fact(node_type="Dict", lineno=MATCH.lineno),
        Fact(node_type="Constant", parent=MATCH.lineno, value=MATCH.val, lineno=MATCH.line1),
        Fact(node_type="Constant", parent=MATCH.lineno, value=MATCH.val, lineno=MATCH.line2),
        TEST(lambda line1, line2: line1 != line2)
    )
    def detectDuplicateDictKeys(self, lineno):
        self.declare(Fact(action="duplicateDictKeys", lineno=lineno, penalty=5))

    # ─── R80: Mixed Yield and Return ──────────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.funcLine),
        Fact(node_type="Yield", parent=MATCH.funcLine),
        Fact(node_type="Return", parent=MATCH.funcLine),
    )
    def detectMixedYieldReturn(self, funcLine):
        self.declare(Fact(action="mixedYieldReturn", lineno=funcLine, penalty=5))
