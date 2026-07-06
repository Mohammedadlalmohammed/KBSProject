from experta import MATCH, Fact, Rule, AS, NOT, TEST

class CounterRules:
    # ─── Body Counter ────────────────────────────────────────────────────────
    @Rule(
        Fact(node_type=MATCH.node_type, lineno=MATCH.lineno),
        NOT(Fact(BodyCount=MATCH.bodyCount, lineno=MATCH.lineno)),
    )
    def createBodyCounter2(self, lineno, node_type):
        self.declare(Fact(BodyCount=0, lineno=lineno, type=node_type))

    @Rule(
        Fact(node_type=MATCH.node_type1, lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type=MATCH.node_type, lineno=MATCH.line),
        AS.bodyCounts << Fact(BodyCount=MATCH.BodyCount, lineno=MATCH.lineno),
        NOT(Fact(counted="bodyCount", lineno=MATCH.line)),
    )
    def calculateBodyCounter2(self, line, lineno, BodyCount, bodyCounts):
        self.declare(Fact(counted="bodyCount", lineno=line))
        self.modify(bodyCounts, BodyCount=BodyCount + 1, lineno=lineno)

    # ─── Args Counter ────────────────────────────────────────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        NOT(Fact(argsCount=MATCH.argsCount, lineno=MATCH.lineno)),
    )
    def createArgsCounter(self, lineno):
        self.declare(Fact(argsCount=0, lineno=lineno))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type="arg", arg=MATCH.arg, lineno=MATCH.line),
        AS.args << Fact(argsCount=MATCH.argsCount, lineno=MATCH.lineno),
        NOT(Fact(counted="arg", arg=MATCH.arg, lineno=MATCH.line)),
    )
    def calculateArgsCounter(self, line, arg, lineno, argsCount, args):
        self.declare(Fact(counted="arg", arg=arg, lineno=line))
        self.modify(args, argsCount=argsCount + 1, lineno=lineno)

    # ─── Local Var Counter ───────────────────────────────────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        NOT(Fact(localVarCount=MATCH.localVarCount, lineno=MATCH.lineno)),
    )
    def createLocalVarCounter(self, lineno):
        self.declare(Fact(localVarCount=0, lineno=lineno))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type=MATCH.node_type, lineno=MATCH.line),
        AS.localVarCounts << Fact(localVarCount=MATCH.localVarCount, lineno=MATCH.lineno),
        TEST(lambda node_type: node_type in ["Assign", "AnnAssign"]),
        NOT(Fact(counted="localVar", lineno=MATCH.line)),
    )
    def calculateLocalVarCounter(self, line, lineno, localVarCount, localVarCounts):
        self.declare(Fact(counted="localVar", lineno=line))
        self.modify(localVarCounts, localVarCount=localVarCount + 1, lineno=lineno)

    # ─── Return Counter ──────────────────────────────────────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        NOT(Fact(returnCount=MATCH.returnCount, lineno=MATCH.lineno)),
    )
    def createReturnCounter0(self, lineno):
        self.declare(Fact(returnCount=0, lineno=lineno))

    @Rule(
        Fact(node_type=MATCH.node_type, lineno=MATCH.lineno, parent=MATCH.parent),
        Fact(node_type="Return", lineno=MATCH.line, parent=MATCH.lineno),
        NOT(Fact(counted="return", lineno=MATCH.line)),
    )
    def createTempParent(self, line, lineno):
        self.declare(Fact(type='return', parent=lineno, lineno=line))
        self.declare(Fact(counted="return", lineno=line))

    @Rule(
        Fact(node_type=MATCH.node_type, lineno=MATCH.parent, parent=MATCH.grandParent),
        NOT(Fact(node_type="FunctionDef", lineno=MATCH.parent)),
        NOT(Fact(node_type="arg", lineno=MATCH.parent)),
        AS.tempParent << Fact(type='return', parent=MATCH.parent, lineno=MATCH.lineno),
    )
    def calculateReturnCounter(self, tempParent, grandParent):
        self.modify(tempParent, parent=grandParent)

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        Fact(type='return', parent=MATCH.lineno, lineno=MATCH.line),
        AS.returnCounter << Fact(returnCount=MATCH.returnCount, lineno=MATCH.lineno),
        NOT(Fact(counted="tempParent", lineno=MATCH.line))
    )
    def calculateReturnCounter2(self, line, returnCounter, returnCount):
        self.declare(Fact(counted="tempParent", lineno=line))
        self.modify(returnCounter, returnCount=returnCount + 1)

    # ─── Max Depth Counter ───────────────────────────────────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        NOT(Fact(maxDepth=MATCH.maxDepth, lineno=MATCH.lineno)),
    )
    def createMaxDepth(self, lineno):
        self.declare(Fact(maxDepth=0, lineno=lineno))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        NOT(Fact(depth=MATCH.depth, lineno=MATCH.lineno)),
    )
    def createDepthCounter(self, lineno):
        self.declare(Fact(depth=0, lineno=lineno, functionLine=lineno))

    @Rule(
        AS.md << Fact(maxDepth=MATCH.maxDepth, lineno=MATCH.lineno),
        Fact(depth=MATCH.depth, functionLine=MATCH.lineno),
        TEST(lambda maxDepth, depth: maxDepth < depth),
    )
    def calculateMaxDepth(self, md, depth):
        self.modify(md, maxDepth=depth)

    @Rule(
        Fact(depth=MATCH.depth1, lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type=MATCH.node_type, lineno=MATCH.line),
        TEST(lambda node_type: node_type in ["If", "For", "While", "Try", "With"]),
        Fact(depth=MATCH.depth, lineno=MATCH.lineno, functionLine=MATCH.functionLine),
        NOT(Fact(counted="depth", lineno=MATCH.line)),
    )
    def calculateDepth(self, depth, line, lineno, functionLine):
        self.declare(Fact(counted="depth", lineno=line))
        self.declare(Fact(depth=depth + 1, lineno=line, functionLine=functionLine))

    # ─── Class Function Counter ──────────────────────────────────────────────
    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.lineno),
        NOT(Fact(functionCount=MATCH.functionCount, lineno=MATCH.lineno)),
    )
    def createClassFunctionCounter(self, lineno):
        self.declare(Fact(functionCount=0, lineno=lineno))

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type="FunctionDef", lineno=MATCH.line, name=MATCH.function),
        AS.functionCounter << Fact(functionCount=MATCH.functionCount, lineno=MATCH.lineno),
        NOT(Fact(counted="classFunc", function=MATCH.function, lineno=MATCH.line)),
    )
    def calculateClassFunctionCounter(self, line, function, lineno, functionCount, functionCounter):
        self.declare(Fact(counted="classFunc", function=function, lineno=line))
        self.modify(functionCounter, functionCount=functionCount + 1, lineno=lineno)
