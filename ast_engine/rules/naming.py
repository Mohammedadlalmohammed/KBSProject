import ast
import re
from typing import Set
from experta import MATCH, Fact, Rule, TEST, OR, AND, NOT

ALLOWED_MAGIC_NUMBERS = {0, 1, -1, 2, 0.0, 1.0, 100}
SECRET_KEYWORDS = ("password", "passwd", "secret", "token", "api_key", "apikey", "auth_key", "access_key", "private_key", "credential")

BUILTIN_NAMES: Set[str] = {
    "list", "dict", "str", "int", "set", "tuple", "float", "bool", "id", "type",
    "dir", "len", "range", "print", "input", "open", "map", "filter", "zip",
    "sum", "min", "max", "abs", "round", "sorted", "reversed", "enumerate",
    "hash", "hex", "oct", "bin", "format", "repr", "object", "super",
    "property", "staticmethod", "classmethod", "isinstance", "issubclass",
    "callable", "iter", "next", "bytes", "bytearray", "memoryview", "complex", "frozenset",
}
MEANINGLESS_NAMES: Set[str] = {
    "temp", "tmp", "data", "info", "stuff", "var", "obj", "val",
    "foo", "bar", "baz", "qux", "thing", "item", "result", "res",
    "ret", "value", "output", "out", "inp", "x1", "x2",
}
HUNGARIAN_PREFIXES = (
    "str_", "int_", "lst_", "list_", "dict_", "set_",
    "tpl_", "b_", "f_", "n_", "s_", "arr_", "obj_",
)

class NamingRules:
    # ─── Import Rules ─────────────────────────────────────────
    @Rule(
        Fact(node_type="Import", lineno=MATCH.lineno),
        Fact(node_type="alias", parent=MATCH.lineno, name="*")
    )
    def detectWildcardImports(self, lineno):
        self.declare(Fact(action="WildcardImports", lineno=lineno, penalty=10))

    @Rule(
        Fact(node_type="ImportFrom", lineno=MATCH.lineno),
        Fact(node_type="alias", parent=MATCH.lineno, name="*"),
    )
    def detectWildcardImportsFrom(self, lineno):
        self.declare(Fact(action="WildcardImportsFrom", lineno=lineno, penalty=10))

    # ─── R66: Magic Numbers ───────────────────────────────────
    @Rule(
        Fact(node_type="Constant", lineno=MATCH.lineno, value=MATCH.val, type=MATCH.type),
        TEST(lambda type, val: type in ["int", "float"] and val not in ALLOWED_MAGIC_NUMBERS)
    )
    def detectMagicNumbers(self, lineno):
        self.declare(Fact(action="magicNumber", lineno=lineno, penalty=10))

    # ─── R67: Hardcoded Secrets ───────────────────────────────
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        Fact(node_type="Constant", parent=MATCH.lineno, type="str"),
        TEST(lambda name: any(sec in name.lower() for sec in SECRET_KEYWORDS))
    )
    def detectHardcodedSecrets(self, lineno):
        self.declare(Fact(action="hardcodedSecret", lineno=lineno, penalty=10))

    # ─── R4: Non-Snake_Case function name ─────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno, name=MATCH.name),
        TEST(lambda name: not bool(re.match(r"^[a-z_][a-z0-9_]*$", name)) and not name.startswith("__"))
    )
    def detectNonSnakeCaseFunction(self, lineno):
        self.declare(Fact(action="nonSnakeCaseFunction", lineno=lineno))

    # ─── R9: Consecutive Underscores ──────────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno, name=MATCH.name),
        TEST(lambda name: "__" in name and not (name.startswith("__") and name.endswith("__")))
    )
    def detectConsecutiveUnderscores(self, lineno):
        self.declare(Fact(action="consecutiveUnderscores", lineno=lineno))

    # ─── R5: Non-CamelCase class name ─────────────────────────
    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.lineno, name=MATCH.name),
        TEST(lambda name: not bool(re.match(r"^[A-Z][a-zA-Z0-9]*$", name)))
    )
    def detectNonCamelCaseClass(self, lineno):
        self.declare(Fact(action="nonCamelCaseClass", lineno=lineno))

    # ─── R1: Misleading Names (shadowing built-ins) ───────────
    @Rule(
        Fact(node_type="Name", lineno=MATCH.lineno, id=MATCH.name, ctx=MATCH.ctx),
        TEST(lambda name, ctx: name in BUILTIN_NAMES and ctx is not None)
    )
    def detectMisleadingName(self, lineno, name):
        self.declare(Fact(action="misleadingName", lineno=lineno, varName=name))

    # ─── R2: Single Letter Variables ──────────────────────────
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        TEST(lambda name: len(name) == 1 and name not in {"i", "j", "k", "x", "y", "z", "n", "_", "e", "f"})
    )
    def detectSingleLetterVar(self, lineno, name):
        self.declare(Fact(action="singleLetterVar", lineno=lineno, varName=name))

    # ─── R3: Meaningless Names ────────────────────────────────
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        TEST(lambda name: name in MEANINGLESS_NAMES)
    )
    def detectMeaninglessName(self, lineno, name):
        self.declare(Fact(action="meaninglessName", lineno=lineno, varName=name))

    # ─── R7: Hungarian Notation ───────────────────────────────
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        TEST(lambda name: name.startswith(HUNGARIAN_PREFIXES))
    )
    def detectHungarianNotation(self, lineno, name):
        self.declare(Fact(action="hungarianNotation", lineno=lineno, varName=name))

    # ─── R8: Excessively Long Names ───────────────────────────
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        TEST(lambda name: len(name) > 35)
    )
    def detectTooLongName(self, lineno, name):
        self.declare(Fact(action="tooLongName", lineno=lineno, varName=name))
