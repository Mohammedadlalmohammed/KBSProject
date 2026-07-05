from experta import MATCH, Fact, Rule, AS, NOT, TEST

class ExceptionRules:
    # R41: Bare Except
    @Rule(
        Fact(node_type="ExceptHandler", lineno=MATCH.lineno, type=None),
    )
    def detectBareExcept(self, lineno):
        self.declare(Fact(action="bareExcept", lineno=lineno))

    # R43: Except Pass
    @Rule(
        Fact(node_type="ExceptHandler", lineno=MATCH.lineno),
        Fact(BodyCount=1, lineno=MATCH.lineno, type="ExceptHandler"),
        Fact(node_type="Pass", parent=MATCH.lineno),
    )
    def detectExceptPass(self, lineno):
        self.declare(Fact(action="exceptPass", lineno=lineno))

    # R42: Broad Exception
    @Rule(
        Fact(node_type="ExceptHandler", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="Exception"),
    )
    def detectBroadException(self, lineno):
        self.declare(Fact(action="broadException", lineno=lineno))

    # R48: Generic Raise
    @Rule(
        Fact(node_type="Raise", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Name", parent=MATCH.callLine, id="Exception"),
    )
    def detectGenericRaise(self, lineno):
        self.declare(Fact(action="genericRaise", lineno=lineno))

    # R44: Bloated Try Block
    @Rule(
        Fact(node_type="Try", lineno=MATCH.lineno, BodyCount=MATCH.bodyCount),
        TEST(lambda bodyCount: bodyCount > 10),
    )
    def detectBloatedTry(self, lineno):
        self.declare(Fact(action="bloatedTry", lineno=lineno))

