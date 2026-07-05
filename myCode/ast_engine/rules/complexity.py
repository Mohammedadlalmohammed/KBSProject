from experta import MATCH, Fact, Rule, TEST

class ComplexityRules:
    @Rule(
        Fact(maxDepth=MATCH.maxDepth, lineno=MATCH.lineno),
        TEST(lambda maxDepth: maxDepth > 4),
    )
    def detectNestingDepth(self, lineno):
        self.declare(Fact(action="nesting_depth", lineno=lineno))

    # R32: Else After Return
    @Rule(
        Fact(node_type="If", lineno=MATCH.lineno),
        Fact(node_type="Return", parent=MATCH.lineno),
        Fact(node_type="orelse", parent=MATCH.lineno), # Has an orelse block
    )
    def detectElseAfterReturn(self, lineno):
        self.declare(Fact(action="elseAfterReturn", lineno=lineno))

    # R39: Collapsible Nested Ifs
    @Rule(
        Fact(node_type="If", lineno=MATCH.lineno, parent=MATCH.parent),
        Fact(node_type="If", lineno=MATCH.childLine, parent=MATCH.lineno),
        # Assuming BodyCount=1 for the parent IF, which indicates the only thing in the parent IF is another IF
        Fact(BodyCount=1, lineno=MATCH.lineno, type="If"),
    )
    def detectCollapsibleIfs(self, lineno):
        self.declare(Fact(action="collapsibleIfs", lineno=lineno))

    # R35 & R40: Boolean and None Explicit Comparisons
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        Fact(parent=MATCH.lineno, node_type="Constant", value=MATCH.val),
        TEST(lambda val: val in [True, False, None, "bool", "NoneType"]),
    )
    def detectExplicitComparison(self, lineno):
        self.declare(Fact(action="explicitComparison", lineno=lineno))

