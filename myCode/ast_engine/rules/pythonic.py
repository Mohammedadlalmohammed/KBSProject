from experta import MATCH, Fact, Rule, NOT, TEST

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

