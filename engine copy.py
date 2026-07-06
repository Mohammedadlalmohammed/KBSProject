from collections.abc import Iterable
from ast import arg
import collections
import ast
from ast import FunctionDef
from ast import ClassDef
from ast import arguments

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, AND, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST


class CleanCodeVisitor(ast.NodeVisitor):
    CONCERN_KEYWORDS = (
        "validate",
        "save",
        "send",
        "email",
        "update",
        "archive",
        "notify",
        "create",
        "process",
        "delete",
        "log",
        "cache",
        "parse",
        "render",
        "fetch",
    )

    def __init__(self):
        self.facts = []

    def visit_FunctionDef(self, node: FunctionDef):
        self.facts.append(
            dict(
                type="FunctionDef",
                name=node.name,
                lineno=node.lineno,
                count=len(node.args.args),
                max_depth=self._get_nesting_depth(node),
            )
        )

    def visit_ClassDef(self, node: ClassDef):
        self.facts.append(
            dict(
                type="ClassDef",
                name=node.name,
                lineno=node.lineno,
                count=len(node.body),
            )
        )


class CleanCodeTransformer(ast.NodeTransformer):
    def __init__(self, decisions):
        self.decisions = decisions

    def visit_FunctionDef(self, node: FunctionDef):
        if node.name != self.decisions:
            return node
        node.args.args = [arg("dto")]
        return node


class CleanCode(KnowledgeEngine, ast.NodeVisitor):
    @Rule(AS.s << Fact(sourceCode=MATCH.sourceCode))
    def extractFacts(self, sourceCode, s):
        self.retract(s)
        tree = ast.parse(sourceCode)
        self.declare(Fact(tree=tree))

        for child in tree.body:
            self.addfacts(child)
        print()

    def visit_FunctionDef(self, node: FunctionDef):
        self.declare(
            Fact(
                type="FunctionDef",
                name=node.name,
                lineno=node.lineno,
                count=len(node.args.args),
            )
        )

    def visit_ClassDef(self, node: ClassDef):
        print(node)
        self.addfacts(node)
        self.declare(
            Fact(
                type="ClassDef",
                name=node.name,
                lineno=node.lineno,
                count=len(node.body),
            )
        )

    def addfacts(self, node, parent=None):
        if not isinstance(node, ast.AST):
            return None
        fact_data = {"node_type": type(node).__name__}
        if(hasattr(node, "lineno")):
            fact_data["lineno"] = node.lineno
        if(hasattr(node, "col_offset")):
            fact_data["col_offset"] = node.col_offset

        for attr_name, attr_value in ast.iter_fields(node):
            if attr_name == "CleanCodeVisitor":
                print()
            if isinstance(attr_value, list):
                for i in attr_value:
                    self.addfacts(i, node.lineno)
            elif isinstance(attr_value, arguments):
                for i in attr_value.args:
                    self.addfacts(i, node.lineno)
            elif isinstance(attr_value, ast.AST):
                self.addfacts(attr_value, node.lineno)
                # if hasattr(attr_value, "id"):
                #     fact_data[attr_name] = attr_value.id
                # # if hasattr(attr_value, "value"):
                # #     fact_data[attr_name] = type(attr_value).__name__
                # if attr_name == "value":
                #     fact_data[attr_name] = type(attr_value).__name__
                # fact_data["type"] = type(attr_value).__name__
            else:
                fact_data[attr_name] = attr_value

        self.declare(
            Fact(
                # lineno=node.lineno,
                # col_offset=node.col_offset,
                parent=parent,
                **fact_data,
            )
        )
        if hasattr(node, "body") and node.body:
            for child in node.body:
                self.addfacts(child, node.lineno)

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

    @Rule(
        Fact(BodyCount=1, lineno=MATCH.lineno, type=MATCH.node_type),
        Fact(node_type='Pass', parent=MATCH.lineno)
    )
    def detectEmptyFunction(self, lineno, node_type):
        self.declare(
            Fact(
                action="Empty" + node_type,
                lineno=lineno,
            )
        )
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
        NOT(Fact(counted=True, arg=MATCH.arg, lineno=MATCH.line)),
    )
    def calculateArgsCounter(self, line, arg, lineno, argsCount, args):
        self.declare(Fact(counted=True, arg=arg, lineno=line))
        self.modify(args, argsCount=argsCount + 1, lineno=lineno)

    @Rule(
        Fact(argsCount=MATCH.argsCount, lineno=MATCH.lineno),
        TEST(lambda argsCount: argsCount > 4),
    )
    def detectTooManyArgs(self, lineno):
        self.declare(
            Fact(
                action="tooManyArgs",
                lineno=lineno,
            )
        )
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
        TEST(lambda node_type : node_type == "Assign" or node_type == "AnnAssign"),
        NOT(Fact(counted=True,  lineno=MATCH.line)),
    )
    def calculateLocalVarCounter(self, line, lineno, localVarCount, localVarCounts):
        self.declare(Fact(counted=True, lineno=line))
        self.modify(localVarCounts, localVarCount=localVarCount + 1, lineno=lineno)

    @Rule(
        Fact(localVarCount=MATCH.localVarCount, lineno=MATCH.lineno),
        TEST(lambda localVarCount: localVarCount > 16),
    )
    def detectTooManyLocalVars(self, lineno):
        self.declare(
            Fact(
                action="tooManyLocalVars",
                lineno=lineno,
            )
        )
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
        self.declare(Fact(type='return', parent=lineno, lineno=line),)
        self.declare(Fact(counted="return", lineno=line))
    @Rule(
        Fact(node_type=MATCH.node_type, lineno=MATCH.parent, parent=MATCH.grandParent),
        NOT(Fact(node_type="FunctionDef", lineno=MATCH.parent, parent=MATCH.grandParent)),
        NOT(Fact(node_type="arg", lineno=MATCH.parent, parent=MATCH.grandParent)),
        AS.tempParent << Fact(type='return', parent=MATCH.parent, lineno=MATCH.lineno),
    )
    def calculateReturnCounter(self, tempParent, grandParent):
        print(tempParent)
        self.modify(tempParent, parent=grandParent)
    @Rule(
        Fact(BodyCount=MATCH.BodyCount, lineno=MATCH.lineno, type=MATCH.type),
        TEST(lambda BodyCount: BodyCount > 32 ),
    )
    def detectTooLargeBody(self, lineno, type):
        self.declare(Fact(action="tooLargeBody", lineno=lineno, type=type))
    
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        Fact(type='return', parent=MATCH.lineno, lineno=MATCH.line),
        AS.returnCounter << Fact(returnCount=MATCH.returnCount, lineno=MATCH.lineno),
        NOT(Fact(counted="tempParent", lineno=MATCH.line))
    )
    def calculateReturnCounter2(self, line, returnCounter, returnCount):
        self.declare(Fact(counted="tempParent", lineno=line))
        self.modify(returnCounter, returnCount=returnCount + 1)
    
    @Rule(
        Fact(returnCount=MATCH.returnCount, lineno=MATCH.lineno),
        TEST(lambda returnCount: returnCount > 4),
    )
    def detectTooManyReturns(self, lineno):
        self.declare(
            Fact(
                action="tooManyReturns",
                lineno=lineno,
            )
        )

    @Rule(
        AS.f
        << Fact(
            action="tooManyArgs",
            name=MATCH.name,
            lineno=MATCH.lineno,
            col_offset=MATCH.col_offset,
        ),
        AS.t << Fact(tree=MATCH.tree),
    )
    def solveTooManyArgs(self, tree, t, f, name):
        refactorer = CleanCodeTransformer(name)
        cleaned_tree = refactorer.visit(tree)
        self.modify(t, tree=cleaned_tree)
        self.retract(f)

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
        AS.d << Fact(depth=MATCH.depth, functionLine=MATCH.lineno),
        TEST(lambda maxDepth, depth: maxDepth < depth),
    )
    def calculateMaxDepth(self, md, depth):
        # self.declare(Fact(counted="depth", lineno=lineno))
        self.modify(md, maxDepth=depth)

    @Rule(
        Fact(depth=MATCH.depth1, lineno=MATCH.lineno),
        # OR(
        #     Fact(parent=MATCH.lineno, node_type="If"),
        #     Fact(parent=MATCH.lineno, node_type="For"),
        #     Fact(parent=MATCH.lineno, node_type="While"),
        #     Fact(parent=MATCH.lineno, node_type="Try"),
        #     Fact(parent=MATCH.lineno, node_type="With"),
        # ),
        Fact(parent=MATCH.lineno, node_type=MATCH.node_type, lineno=MATCH.line),
        TEST(lambda node_type: node_type in ["If", "For", "While", "Try", "With"]),
        AS.d
        << Fact(
            depth=MATCH.depth, lineno=MATCH.lineno, functionLine=MATCH.functionLine
        ),
        NOT(Fact(counted="depth", lineno=MATCH.line)),
    )
    def calculateDepth(self, d, depth, line, lineno, functionLine):
        # self.declare(Fact(counted="depth", lineno=lineno))
        self.declare(Fact(depth=depth + 1, lineno=line, functionLine=functionLine))

    @Rule(
        Fact(maxDepth=MATCH.maxDepth, lineno=MATCH.lineno),
        TEST(lambda maxDepth: maxDepth > 4),
    )
    def detectNestingDepth(self, lineno):
        self.declare(
            Fact(
                action="nesting_depth",
                lineno=lineno,
            )
        )

    @Rule(
        AS.f
        << Fact(
            action="tooManyArgs",
            name=MATCH.name,
            lineno=MATCH.lineno,
            col_offset=MATCH.col_offset,
        ),
        AS.t << Fact(tree=MATCH.tree),
    )
    def solveDeepNested(self, tree, t, f, name):
        refactorer = CleanCodeTransformer(name)
        cleaned_tree = refactorer.visit(tree)
        self.modify(t, tree=cleaned_tree)
        self.retract(f)

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.lineno),
        Fact(node_type="arg", annotation=None, parent=MATCH.lineno),
    )
    def detectBadAnnotations(self, lineno):
        self.declare(
            Fact(
                action="bad_annotations",
                lineno=lineno,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        Fact(node_type="FunctionDef", lineno=MATCH.lineno, parent=MATCH.classLine),
        NOT(Fact(node_type="arg", parent=MATCH.lineno)),
    )
    def detectNoSelfArg(self, lineno):
        self.declare(
            Fact(
                action="noSelfArgs",
                lineno=lineno,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        NOT(Fact(node_type="FunctionDef", name="__init__", parent=MATCH.classLine)),
    )
    def detectNoInit(self, classLine):
        self.declare(
            Fact(
                action="noInit",
                lineno=classLine,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        NOT(
            Fact(
                node_type="FunctionDef",
                name="__init__",
                parent=MATCH.classLine,
                returns=None,
            )
        ),
    )
    def detectInitreturnvalue(self, classLine):
        self.declare(
            Fact(
                action="initReturnValue",
                lineno=classLine,
            )
        )

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.functionLine),
        Fact(node_type="FunctionDef", parent=MATCH.functionLine),
    )
    def detectFunctionInFunction(self, functionLine):
        self.declare(
            Fact(
                action="functionInFunction",
                lineno=functionLine,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", parent=MATCH.classLine),
        Fact(node_type="FunctionDef", lineno=MATCH.classLine),
    )
    def detectClassInFunction(self, classLine):
        self.declare(
            Fact(
                action="classInFunction",
                lineno=classLine,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", parent=MATCH.classLine),
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
    )
    def detectClassInClass(self, classLine):
        self.declare(
            Fact(
                action="classInClass",
                lineno=classLine,
            )
        )
    @Rule(
        Fact(node_type="Import", lineno=MATCH.lineno),
        Fact(node_type="alias", parent=MATCH.lineno, name=MATCH.name),
    )
    def detectWildcardImports(self, lineno):
        self.declare(
            Fact(
                action="WildcardImports",
                lineno=lineno,
            )
        )
    @Rule(
        Fact(node_type="ImportFrom", lineno=MATCH.lineno),
        Fact(node_type="alias", parent=MATCH.lineno, name="*"),
    )
    def detectWildcardImportsFrom(self, lineno):
        self.declare(
            Fact(
                action="WildcardImportsFrom",
                lineno=lineno,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        OR(
            NOT(
                Fact(
                    node_type="Expr",
                    parent=MATCH.classLine,
                    type="Constant",
                )
            ),
            AND(
                Fact(
                    node_type="Expr",
                    parent=MATCH.functionLine,
                    type="Constant",
                    lineno=MATCH.lineno1,
                ),
                Fact(lineno=MATCH.lineno2, parent=MATCH.classLine),
                TEST(lambda classLine, lineno1, lineno2: lineno2 < lineno1),
            ),
        ),
    )
    def detectNoDocStringForClass(self, classLine):
        self.declare(
            Fact(
                action="noDocStringForClass",
                lineno=classLine,
            )
        )

    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.functionLine),
        OR(
            NOT(
                Fact(
                    node_type="Expr",
                    parent=MATCH.functionLine,
                    type="Constant",
                )
            ),
            AND(
                Fact(
                    node_type="Expr",
                    parent=MATCH.functionLine,
                    type="Constant",
                    lineno=MATCH.lineno1,
                ),
                Fact(lineno=MATCH.lineno2, parent=MATCH.functionLine, value=MATCH.value),
                TEST(lambda classLine, lineno1, lineno2: lineno2 < lineno1),
            ),
        ),
    )
    def detectNoDocStringForFunction(self, functionLine):
        self.declare(
            Fact(
                action="noDocStringForFunction",
                lineno=functionLine,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", parent=MATCH.classLine),
        Fact(
            node_type="FunctionDef",
            name=MATCH.functionName,
            parent=MATCH.classLine,
            lineno=MATCH.functionLine,
        ),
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
        self.declare(
            Fact(
                action="hasClassVarShadowing",
                lineno=classLine,
            )
        )

    @Rule(
        Fact(node_type="ClassDef", lineno=MATCH.classLine),
        OR(
            Fact(
                node_type="Assign",
                annotation=MATCH.annotation,
                parent=MATCH.classLine,
            ),
            Fact(
                node_type="Assign",
                annotation=MATCH.annotation,
                parent=MATCH.classLine,
            ),
            Fact(
                node_type="Assign",
                annotation=MATCH.annotation,
                parent=MATCH.classLine,
            ),
            Fact(
                node_type="AnnAssign",
                annotation=MATCH.annotation,
                parent=MATCH.classLine,
            ),
            Fact(
                node_type="AnnAssign",
                annotation=MATCH.annotation,
                parent=MATCH.classLine,
            ),
            Fact(
                node_type="AnnAssign",
                annotation=MATCH.annotation,
                parent=MATCH.classLine,
            ),
        ),
        # TEST(lambda value: isinstance(value, (ast.List, ast.Dict, ast.Set))),
    )
    def detectHasMutableAttributes(self, classLine):
        self.declare(
            Fact(
                action="hasMutableAttributes",
                lineno=classLine,
            )
        )

    @Rule(
        NOT(Fact(action=MATCH.action)),
        Fact(tree=MATCH.tree),
    )
    def finish(self, tree):
        ast.fix_missing_locations(tree)
        print(ast.unparse(tree))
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
        NOT(Fact(counted=True, function=MATCH.function, lineno=MATCH.line)),
    )
    def calculateClassFunctionCounter(self, line, function, lineno, functionCount, functionCounter):
        self.declare(Fact(counted=True, function=function, lineno=line))
        self.modify(functionCounter, functionCount=functionCount + 1, lineno=lineno)

    @Rule(
        Fact(functionCount=MATCH.functionCount, lineno=MATCH.lineno),
        TEST(lambda functionCount: functionCount > 16),
    )
    def detectTooManyFunctionInClass(self, lineno):
        self.declare(
            Fact(
                action="tooManyFunctionInClass",
                lineno=lineno,
            )
        )



    # ─── R70: Print in Production ─────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="print"),
    )
    def detectPrint(self, lineno):
        self.declare(Fact(action="printInProduction", lineno=lineno))

    # ─── R71: Assert in Production ────────────────────────────
    @Rule(
        Fact(node_type="Assert", lineno=MATCH.lineno),
    )
    def detectAssert(self, lineno):
        self.declare(Fact(action="assertInProduction", lineno=lineno))

    # ─── R65: Global Statement ────────────────────────────────
    @Rule(
        Fact(node_type="Global", lineno=MATCH.lineno),
    )
    def detectGlobal(self, lineno):
        self.declare(Fact(action="globalStatement", lineno=lineno))

    # ─── R57: Type Comparison ─────────────────────────────────
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Name", parent=MATCH.callLine, id="type"),
    )
    def detectTypeComparison(self, lineno):
        self.declare(Fact(action="typeComparison", lineno=lineno))

    # ─── R60: Unnecessary Pass ────────────────────────────────
    @Rule(
        Fact(node_type=MATCH.node_type, lineno=MATCH.lineno, BodyCount=MATCH.bodyCount),
        TEST(lambda bodyCount: bodyCount > 1),
        Fact(node_type="Pass", parent=MATCH.lineno, lineno=MATCH.passLine),
    )
    def detectUnnecessaryPass(self, passLine):
        self.declare(Fact(action="unnecessaryPass", lineno=passLine))

    # ─── R51: Range-Len Antipattern ───────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="range"),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.lenCallLine),
        Fact(node_type="Name", parent=MATCH.lenCallLine, id="len"),
    )
    def detectRangeLen(self, lineno):
        self.declare(Fact(action="rangeLenAntipattern", lineno=lineno))

    # ─── R55: String Concatenation In Loop ────────────────────
    @Rule(
        OR(
            Fact(node_type="For", lineno=MATCH.loopLine),
            Fact(node_type="While", lineno=MATCH.loopLine),
        ),
        Fact(node_type="AugAssign", parent=MATCH.loopLine, lineno=MATCH.assignLine),
        Fact(node_type="Add", parent=MATCH.assignLine),
    )
    def detectStringConcatInLoop(self, assignLine):
        self.declare(Fact(action="stringConcatInLoop", lineno=assignLine))

    # ─── R56: Old String Formatting (% formatting) ───────────
    @Rule(
        Fact(node_type="BinOp", lineno=MATCH.lineno),
        Fact(node_type="Mod", parent=MATCH.lineno),
        Fact(node_type="Constant", type="str", parent=MATCH.lineno),
    )
    def detectOldFormattingMod(self, lineno):
        self.declare(Fact(action="oldStringFormatting", lineno=lineno))

    # ─── R56: Old String Formatting (.format()) ──────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(
            node_type="Attribute",
            parent=MATCH.lineno,
            attr="format",
            lineno=MATCH.attrLine,
        ),
        Fact(node_type="Constant", type="str", parent=MATCH.attrLine),
    )
    def detectOldFormattingFormat(self, lineno):
        self.declare(Fact(action="oldStringFormatting", lineno=lineno))

    # ─── R58: Assigned Lambda ─────────────────────────────────
    @Rule(
        Fact(node_type="Assign", lineno=MATCH.lineno),
        Fact(node_type="Lambda", parent=MATCH.lineno),
    )
    def detectAssignedLambda(self, lineno):
        self.declare(Fact(action="assignedLambda", lineno=lineno))

    # ─── R54: Dict Keys Antipattern ───────────────────────────
    @Rule(
        Fact(node_type="For", lineno=MATCH.lineno),
        Fact(node_type="Call", parent=MATCH.lineno, lineno=MATCH.callLine),
        Fact(node_type="Attribute", parent=MATCH.callLine, attr="keys"),
    )
    def detectDictKeysAntipattern(self, lineno):
        self.declare(Fact(action="dictKeysAntipattern", lineno=lineno))

    # ─── R68: Eval/Exec Usage ─────────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id=MATCH.name),
        TEST(lambda name: name in ["eval", "exec"]),
    )
    def detectEvalExec(self, lineno):
        self.declare(Fact(action="evalExecUsage", lineno=lineno))

    # ─── R64: sys.exit deep ──────────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(
            node_type="Attribute",
            parent=MATCH.lineno,
            attr="exit",
            lineno=MATCH.attrLine,
        ),
        Fact(node_type="Name", parent=MATCH.attrLine, id="sys"),
    )
    def detectSysExit(self, lineno):
        self.declare(Fact(action="sysExitDeep", lineno=lineno))

    # ─── R79: Float Exact Comparison ──────────────────────────
    @Rule(
        Fact(node_type="Compare", lineno=MATCH.lineno),
        OR(
            Fact(node_type="Eq", parent=MATCH.lineno),
            Fact(node_type="NotEq", parent=MATCH.lineno),
        ),
        Fact(node_type="Constant", type="float", parent=MATCH.lineno),
    )
    def detectFloatComparison(self, lineno):
        self.declare(Fact(action="floatExactComparison", lineno=lineno))

    # ─── R75: Open Without With ───────────────────────────────
    @Rule(
        Fact(node_type="Call", lineno=MATCH.lineno),
        Fact(node_type="Name", parent=MATCH.lineno, id="open"),
        Fact(node_type="Assign", lineno=MATCH.assignLine),
        Fact(node_type="Call", parent=MATCH.assignLine, lineno=MATCH.lineno),
    )
    def detectOpenWithoutWith(self, assignLine):
        self.declare(Fact(action="openWithoutWith", lineno=assignLine))

    # ─── R59: Duplicate Dict Keys ─────────────────────────────
    # Detection: Two Constant keys with same value in the same Dict
    @Rule(
        Fact(node_type="Dict", lineno=MATCH.lineno),
        Fact(
            node_type="Constant",
            parent=MATCH.lineno,
            value=MATCH.val,
            lineno=MATCH.line1,
        ),
        Fact(
            node_type="Constant",
            parent=MATCH.lineno,
            value=MATCH.val,
            lineno=MATCH.line2,
        ),
        TEST(lambda line1, line2: line1 != line2),
    )
    def detectDuplicateDictKeys(self, lineno):
        self.declare(Fact(action="duplicateDictKeys", lineno=lineno))

    # ─── R80: Mixed Yield and Return ──────────────────────────
    @Rule(
        Fact(node_type="FunctionDef", lineno=MATCH.funcLine),
        Fact(node_type="Yield", parent=MATCH.funcLine),
        Fact(node_type="Return", parent=MATCH.funcLine),
    )
    def detectMixedYieldReturn(self, funcLine):
        self.declare(Fact(action="mixedYieldReturn", lineno=funcLine))


engine = CleanCode()
engine.reset()
engine.declare(
    Fact(
        sourceCode="""
from ast import ClassDef
from ast import *
import ast
class CleanCodeVisitor(ast.NodeVisitor):
    def mohammed0(self)-> int:
        return "ldkfs"
    def mohammed1(self)-> int:
            return "ldkfs"
    def mohammed2(self)-> int:
            return "ldkfs"
    def mohammed3(self)-> int:
            return "ldkfs"
    def mohammed4(self)-> int:
            return "ldkfs"
    def mohammed5(self)-> int:
            return "ldkfs"
    def mohammed6(self)-> int:
            return "ldkfs"
    def mohammed7(self)-> int:
        x=1
        y=2
        z=3
        w=4
        a=5
        b=6
        c=7
        d=8
        e=9
        f=10
        g=11
        h=12
        i=13
        j=14
        k=15
        l=16
        m=17
        n=18
        o=19
        p=20
        q=21
        r=22
        s=23
        t=24
        u=25
        v=26
        w=27
        x=28
        y=29
        z=30
        return "ldkfs"
    def mohammed8(self)-> int:
            return "ldkfs"
    def mohammed9(self)-> int:
            return "ldkfs"
    def mohammed10(self)-> int:
            return "ldkfs"
    def mohammed11(self)-> int:
            return "ldkfs"
    def mohammed12(self)-> int:
            return "ldkfs"
    def mohammed13(self)-> int:
            return "ldkfs"
    def mohammed14(self)-> int:
            mohammed: String = "mohammed"
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            print("hi")
            return "ldkfs"
    # 5 * 43
    # '''mohammed'''
    shared_memory: bool = 1 & node
    def __init__(self)-> int:
        return "ldkfs"
    def ksdfja():
        pass
    def visit_FunctionDef(self, node, a, b, c, d, e, f, g, h):
        shared_memory: bool = 1 & node & 0 & 1
        if a == True:
            if True == True:
                if True == True:
                    if True == True:
                        if True == True:
                            if True == True:
                                if True == True:
                                    print()
                                else:
                                    return
                            else: 
                                return
                        else:
                            return
                    else:
                        return
                else:
                    return
                if True == True:
                    if True == True:
                        if True == True:
                            if True == True:
                                pass

    def visit_ClassDef(self, node: ClassDef):
        # 434*43
        '''mohammed'''
        self.facts.append(
            dict(
                type="ClassDef",
                name=node.name,
                lineno=node.lineno,
                count=len(node.body),
            )
        )
    def visit_ClassDef1():
        def fundsfa():
            print()
            def lskdf():
                print()
        class fkdasj():
            pass
        self.facts.append(
            dict(
                type="ClassDef",
                name=node.name,
                lineno=node.lineno,
                count=len(node.body),
            )
        )
    class JKLJdlfkjakdf():
        pass

"""
    )
)
engine.run()
print(engine.facts)
