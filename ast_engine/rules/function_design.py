from experta import MATCH, Fact, Rule, TEST, AS, NOT

class FunctionDesignRules:
    @Rule(
        Fact(BodyCount=1, lineno=MATCH.lineno, type=MATCH.node_type),
        Fact(node_type='Pass', parent=MATCH.lineno)
    )
    def detectEmptyFunction(self, lineno, node_type):
        self.declare(Fact(action="Empty" + node_type, lineno=lineno, penalty=5))

    @Rule(
        Fact(argsCount=MATCH.argsCount, lineno=MATCH.lineno),
        TEST(lambda argsCount: argsCount > 4),
    )
    def detectTooManyArgs(self, lineno):
        self.declare(Fact(action="tooManyArgs", lineno=lineno, penalty=15))

    @Rule(
        Fact(localVarCount=MATCH.localVarCount, lineno=MATCH.lineno),
        TEST(lambda localVarCount: localVarCount > 10),
    )
    def detectTooManyLocalVars(self, lineno):
        self.declare(Fact(action="tooManyLocalVars", lineno=lineno, penalty=10))

    @Rule(
        Fact(BodyCount=MATCH.BodyCount, lineno=MATCH.lineno, type=MATCH.type),
        TEST(lambda BodyCount: BodyCount > 30),
    )
    def detectTooLargeBody(self, lineno, type):
        self.declare(Fact(action="tooLargeBody", lineno=lineno, type=type, penalty=15))
    
    @Rule(
        Fact(returnCount=MATCH.returnCount, lineno=MATCH.lineno),
        TEST(lambda returnCount: returnCount > 3),
    )
    def detectTooManyReturns(self, lineno):
        self.declare(Fact(action="tooManyReturns", lineno=lineno, penalty=10))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        Fact(node_type="arg", arg=MATCH.arg_name, annotation=None, parent=MATCH.lineno),
        TEST(lambda arg_name: arg_name not in ["self", "cls"]),
    )
    def detectBadAnnotations(self, lineno):
        self.declare(Fact(action="bad_annotations", lineno=lineno, penalty=10))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.functionLine),
        NOT(Fact(node_type="Expr", parent=MATCH.functionLine, type="Constant")),
    )
    def detectNoDocStringForFunction(self, functionLine):
        self.declare(Fact(action="noDocStringForFunction", lineno=functionLine, penalty=10))

    # R15: Boolean Trap (True/False as positional args in Call)
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type="Constant", value=MATCH.val),
        TEST(lambda val: isinstance(val, bool)), # True/False are bool constants
    )
    def detectBooleanTrap(self, lineno):
        self.declare(Fact(action="booleanTrap", lineno=lineno, penalty=5))

    # R52: Mutable Default Arguments
    @Rule(
        Fact(node_type="arguments", parent=MATCH.functionLine, lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type=MATCH.ntype),
        TEST(lambda ntype: ntype in ["List", "Dict", "Set"])
    )
    def detectMutableDefault(self, functionLine):
        self.declare(Fact(action="mutableDefault", lineno=functionLine, penalty=20))

    # R19/R20: Missing Return Hint
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno, returns=None),
    )
    def detectMissingReturnHint(self, lineno):
        self.declare(Fact(action="missingReturnHint", lineno=lineno, penalty=10))

    # R16: Unused Arguments (basic AST match: argument name not found in any Name(ctx=Load) within the function)
    # Note: To avoid heavy nested NOT matching, we flag any arg that doesn't have a matching Name node.
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.functionLine),
        Fact(node_type="arg", arg=MATCH.arg_name, parent=MATCH.functionLine),
        TEST(lambda arg_name: arg_name not in ["self", "cls"]),
        # We assume if the arg name is not loaded anywhere, it is unused.
        # This is an approximation as it checks the entire AST, but practically works for single functions.
        NOT(Fact(node_type="Name", id=MATCH.arg_name))
    )
    def detectUnusedArgument(self, functionLine, arg_name):
        self.declare(Fact(action=f"unusedArgument_{arg_name}", lineno=functionLine))
