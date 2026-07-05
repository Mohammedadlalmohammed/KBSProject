from experta import MATCH, Fact, Rule, TEST, AS, NOT

class FunctionDesignRules:
    @Rule(
        Fact(BodyCount=1, lineno=MATCH.lineno, type=MATCH.node_type),
        Fact(node_type='Pass', parent=MATCH.lineno)
    )
    def detectEmptyFunction(self, lineno, node_type):
        self.declare(Fact(action="Empty" + node_type, lineno=lineno))

    @Rule(
        Fact(argsCount=MATCH.argsCount, lineno=MATCH.lineno),
        TEST(lambda argsCount: argsCount > 4),
    )
    def detectTooManyArgs(self, lineno):
        self.declare(Fact(action="tooManyArgs", lineno=lineno))

    @Rule(
        Fact(localVarCount=MATCH.localVarCount, lineno=MATCH.lineno),
        TEST(lambda localVarCount: localVarCount > 10),
    )
    def detectTooManyLocalVars(self, lineno):
        self.declare(Fact(action="tooManyLocalVars", lineno=lineno))

    @Rule(
        Fact(BodyCount=MATCH.BodyCount, lineno=MATCH.lineno, type=MATCH.type),
        TEST(lambda BodyCount: BodyCount > 30),
    )
    def detectTooLargeBody(self, lineno, type):
        self.declare(Fact(action="tooLargeBody", lineno=lineno, type=type))
    
    @Rule(
        Fact(returnCount=MATCH.returnCount, lineno=MATCH.lineno),
        TEST(lambda returnCount: returnCount > 3),
    )
    def detectTooManyReturns(self, lineno):
        self.declare(Fact(action="tooManyReturns", lineno=lineno))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        Fact(node_type="arg", annotation=None, parent=MATCH.lineno),
    )
    def detectBadAnnotations(self, lineno):
        self.declare(Fact(action="bad_annotations", lineno=lineno))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.functionLine),
        NOT(Fact(node_type="Expr", parent=MATCH.functionLine, type="Constant")),
    )
    def detectNoDocStringForFunction(self, functionLine):
        self.declare(Fact(action="noDocStringForFunction", lineno=functionLine))

    # R15: Boolean Trap (True/False as positional args in Call)
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type="Constant", value=MATCH.val),
        TEST(lambda val: val == "bool"), # True/False are bool constants
    )
    def detectBooleanTrap(self, lineno):
        self.declare(Fact(action="booleanTrap", lineno=lineno))

    # R52: Mutable Default Arguments
    @Rule(
        Fact(node_type="arguments", parent=MATCH.functionLine, lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type=MATCH.ntype),
        TEST(lambda ntype: ntype in ["List", "Dict", "Set"])
    )
    def detectMutableDefault(self, functionLine):
        self.declare(Fact(action="mutableDefault", lineno=functionLine))

