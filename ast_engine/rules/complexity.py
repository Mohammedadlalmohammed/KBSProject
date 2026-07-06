from experta import MATCH, Fact, Rule, TEST

class ComplexityRules:
    @Rule(
        Fact(maxDepth=MATCH.maxDepth, lineno=MATCH.lineno),
        TEST(lambda maxDepth: maxDepth > 4),
    )
    def detectNestingDepth(self, lineno):
        self.declare(Fact(action="nesting_depth", lineno=lineno, penalty=15))

    # R32: Else After Return
    @Rule(
        Fact(node_type="If", lineno=MATCH.lineno),
        Fact(node_type="Return", parent=MATCH.lineno),
        Fact(node_type="orelse", parent=MATCH.lineno), # Has an orelse block
    )
    def detectElseAfterReturn(self, lineno):
        self.declare(Fact(action="elseAfterReturn", lineno=lineno, penalty=15))

    # R39: Collapsible Nested Ifs
    @Rule(
        Fact(node_type="If", lineno=MATCH.lineno, parent=MATCH.parent),
        Fact(node_type="If", lineno=MATCH.childLine, parent=MATCH.lineno),
        # Assuming BodyCount=1 for the parent IF, which indicates the only thing in the parent IF is another IF
        Fact(BodyCount=1, lineno=MATCH.lineno, type="If"),
    )
    def detectCollapsibleIfs(self, lineno):
        self.declare(Fact(action="collapsibleIfs", lineno=lineno, penalty=5))

    # R35 & R40: Boolean and None Explicit Comparisons
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type="Constant", value=MATCH.val),
        TEST(lambda val: val in [True, False, None, "bool", "NoneType"]),
    )
    def detectExplicitComparison(self, lineno):
        self.declare(Fact(action="explicitComparison", lineno=lineno, penalty=5))

    # R34: Unnecessary elif after return
    @Rule(
        Fact(node_type="If", lineno=MATCH.lineno),
        Fact(node_type="Return", parent=MATCH.lineno),
        Fact(node_type="orelse", parent=MATCH.lineno, lineno=MATCH.orelseLine),
        Fact(node_type="If", parent=MATCH.orelseLine), # The orelse contains an IF (which is 'elif')
    )
    def detectElifAfterReturn(self, lineno):
        self.declare(Fact(action="elifAfterReturn", lineno=lineno, penalty=5))

    # R36: Length Explicit Comparison
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Name", id="len", parent=MATCH.callLine),
        Fact(node_type="Constant", value=0, parent=MATCH.lineno)
    )
    def detectLengthExplicitComparison(self, lineno):
        self.declare(Fact(action="lengthExplicitComparison", lineno=lineno, penalty=5))

    # R38: Not In Operator (not x in y)
    @Rule(
        Fact(node_type="UnaryOp", lineno=MATCH.lineno),
        Fact(node_type="Not", parent=MATCH.lineno),
        Fact(node_type="Compare", parent=MATCH.lineno, lineno=MATCH.compLine),
        Fact(node_type="In", parent=MATCH.compLine),
    )
    def detectNotInOperator(self, lineno):
        self.declare(Fact(action="notInOperator", lineno=lineno, penalty=5))

    # R37: Complex Boolean Logic (more than 3 bool ops)
    @Rule(
        Fact(node_type="BoolOp", lineno=MATCH.lineno),
        Fact(node_type="values", parent=MATCH.lineno, lineno=MATCH.valuesLine),
        Fact(BodyCount=MATCH.c, lineno=MATCH.valuesLine),
        TEST(lambda c: c > 3)
    )
    def detectComplexBooleanLogic(self, lineno):
        self.declare(Fact(action="complexBooleanLogic", lineno=lineno, penalty=10))
