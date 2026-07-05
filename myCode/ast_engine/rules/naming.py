import ast
import re
from experta import MATCH, Fact, Rule, TEST, OR, AND

ALLOWED_MAGIC_NUMBERS = {0, 1, -1, 2, 0.0, 1.0, 100}
SECRET_KEYWORDS = ("password", "passwd", "secret", "token", "api_key", "apikey", "auth_key", "access_key", "private_key", "credential")

class NamingRules:
    @Rule(
        Fact(node_type="Import", lineno=MATCH.lineno),
        Fact(node_type="alias", parent=MATCH.lineno, name="*")
    )
    def detectWildcardImports(self, lineno):
        self.declare(Fact(action="WildcardImports", lineno=lineno))

    @Rule(
        Fact(node_type="ImportFrom", lineno=MATCH.lineno),
        Fact(node_type="alias", parent=MATCH.lineno, name="*"),
    )
    def detectWildcardImportsFrom(self, lineno):
        self.declare(Fact(action="WildcardImportsFrom", lineno=lineno))

    # R66: Magic Numbers
    @Rule(
        Fact(node_type="Constant", lineno=MATCH.lineno, value=MATCH.val, type=MATCH.type),
        TEST(lambda type, val: type in ["int", "float"] and val not in ALLOWED_MAGIC_NUMBERS)
    )
    def detectMagicNumbers(self, lineno):
        self.declare(Fact(action="magicNumber", lineno=lineno))

    # R67: Hardcoded Secrets
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        Fact(node_type="Constant", parent=MATCH.lineno, type="str"),
        TEST(lambda name: any(sec in name.lower() for sec in SECRET_KEYWORDS))
    )
    def detectHardcodedSecrets(self, lineno):
        self.declare(Fact(action="hardcodedSecret", lineno=lineno))

    # R4: Non-Snake_Case function name
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno, name=MATCH.name),
        TEST(lambda name: not bool(re.match(r"^[a-z_][a-z0-9_]*$", name)) and not name.startswith("__"))
    )
    def detectNonSnakeCaseFunction(self, lineno):
        self.declare(Fact(action="nonSnakeCaseFunction", lineno=lineno))

    # R9: Consecutive Underscores
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno, name=MATCH.name),
        TEST(lambda name: "__" in name and not (name.startswith("__") and name.endswith("__")))
    )
    def detectConsecutiveUnderscores(self, lineno):
        self.declare(Fact(action="consecutiveUnderscores", lineno=lineno))

    # R5: Non-CamelCase class name
    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.lineno, name=MATCH.name),
        TEST(lambda name: not bool(re.match(r"^[A-Z][a-zA-Z0-9]*$", name)))
    )
    def detectNonCamelCaseClass(self, lineno):
        self.declare(Fact(action="nonCamelCaseClass", lineno=lineno))
