from experta import MATCH, Fact, Rule, TEST, OR, AND, NOT

class ClassDesignRules:
    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        Fact(node_type="FunctionDef", lineno=MATCH.lineno, parent=MATCH.classLine),
        NOT(Fact(node_type="arg", parent=MATCH.lineno)),
    )
    def detectNoSelfArg(self, lineno):
        self.declare(Fact(action="noSelfArgs", lineno=lineno, penalty=5))

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        NOT(Fact(node_type="FunctionDef", name="__init__", parent=MATCH.classLine)),
    )
    def detectNoInit(self, classLine):
        self.declare(Fact(action="noInit", lineno=classLine, penalty=10))

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        Fact(node_type="FunctionDef", name="__init__", parent=MATCH.classLine, lineno=MATCH.initLine),
        Fact(node_type="Return", parent=MATCH.initLine, lineno=MATCH.lineline),
        NOT(Fact(parent=MATCH.lineline, value=None))
    )
    def detectInitreturnvalue(self, classLine):
        self.declare(Fact(action="initReturnValue", lineno=classLine, penalty=15))

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.functionLine),
        Fact(node_type="FunctionDef", parent=MATCH.functionLine),
    )
    def detectFunctionInFunction(self, functionLine):
        self.declare(Fact(action="functionInFunction", lineno=functionLine, penalty=10))

    @Rule(
        Fact(node_type="ClassDef", parent=MATCH.classLine),
        Fact(node_type="FunctionDef", lineno=MATCH.classLine),
    )
    def detectClassInFunction(self, classLine):
        self.declare(Fact(action="classInFunction", lineno=classLine, penalty=10))

    @Rule(
        Fact(node_type="ClassDef", parent=MATCH.classLine),
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
    )
    def detectClassInClass(self, classLine):
        self.declare(Fact(action="classInClass", lineno=classLine, penalty=10))

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        NOT(Fact(node_type="Expr", parent=MATCH.classLine, type="Constant")),
    )
    def detectNoDocStringForClass(self, classLine):
        self.declare(Fact(action="noDocStringForClass", lineno=classLine, penalty=5))

    @Rule(
        Fact(node_type="ClassDef", parent=MATCH.classLine),
        Fact(node_type="FunctionDef", parent=MATCH.classLine, lineno=MATCH.functionLine),
        OR(
            Fact(node_type="Assign", target=MATCH.name, parent=MATCH.classLine),
            Fact(node_type="AnnAssign", target=MATCH.name, parent=MATCH.classLine),
        ),
        OR(
            Fact(node_type="Assign", target=MATCH.name, parent=MATCH.functionLine),
            Fact(node_type="AnnAssign", target=MATCH.name, parent=MATCH.functionLine),
            Fact(node_type="arg", arg=MATCH.name, parent=MATCH.functionLine),
        ),
    )
    def detectHasClassVarShadowing(self, classLine):
        self.declare(Fact(action="hasClassVarShadowing", lineno=classLine, penalty=10))

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        OR(
            Fact(node_type="Assign", parent=MATCH.classLine, type="List"),
            Fact(node_type="Assign", parent=MATCH.classLine, type="Dict"),
            Fact(node_type="Assign", parent=MATCH.classLine, type="Set"),
            Fact(node_type="AnnAssign", parent=MATCH.classLine, type="List"),
            Fact(node_type="AnnAssign", parent=MATCH.classLine, type="Dict"),
            Fact(node_type="AnnAssign", parent=MATCH.classLine, type="Set"),
        ),
    )
    def detectHasMutableAttributes(self, classLine):
        self.declare(Fact(action="hasMutableAttributes", lineno=classLine, penalty=20))

    # God Class (R22)
    @Rule(
        Fact(functionCount=MATCH.functionCount, lineno=MATCH.lineno),
        TEST(lambda functionCount: functionCount > 15),
    )
    def detectTooManyFunctionInClass(self, lineno):
        self.declare(Fact(action="godClass", lineno=lineno, penalty=25))

    # Data-Only Class (R23)
    @Rule(
        Fact(functionCount=MATCH.functionCount, lineno=MATCH.lineno),
        TEST(lambda functionCount: functionCount < 2),
    )
    def detectDataOnlyClass(self, lineno):
        self.declare(Fact(action="dataOnlyClass", lineno=lineno, penalty=15))

