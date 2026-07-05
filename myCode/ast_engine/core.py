import ast
from ast import arguments
import collections
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping
from experta import MATCH, Fact, KnowledgeEngine, Rule, AS

class ASTFactExtractor(KnowledgeEngine):
    @Rule(AS.s << Fact(sourceCode=MATCH.sourceCode))
    def extractFacts(self, sourceCode, s):
        self.retract(s)
        tree = ast.parse(sourceCode)
        self.declare(Fact(tree=tree))
        for child in tree.body:
            self.addfacts(child)

    def addfacts(self, node, parent=None):
        if not isinstance(node, ast.AST):
            return None
        
        lineno = getattr(node, "lineno", None)
        fact_data = {"node_type": type(node).__name__}

        for attr_name, attr_value in ast.iter_fields(node):
            if isinstance(attr_value, list):
                for i in attr_value:
                    if isinstance(i, ast.AST):
                        self.addfacts(i, lineno)
            elif isinstance(attr_value, arguments):
                for i in attr_value.args:
                    if isinstance(i, ast.AST):
                        self.addfacts(i, lineno)
            elif isinstance(attr_value, ast.AST):
                if hasattr(attr_value, "id"):
                    fact_data[attr_name] = attr_value.id
                if attr_name == "value":
                    fact_data[attr_name] = type(attr_value).__name__
                fact_data["type"] = type(attr_value).__name__
            else:
                fact_data[attr_name] = attr_value

        self.declare(
            Fact(
                lineno=lineno,
                col_offset=getattr(node, "col_offset", None),
                parent=parent,
                **fact_data,
            )
        )
        
        # Traverse children blocks (body, orelse, handlers, finalbody, comparators)
        for block_name in ["body", "orelse", "handlers", "finalbody", "comparators"]:
            block = getattr(node, block_name, None)
            if block and isinstance(block, list):
                for child in block:
                    if isinstance(child, ast.AST):
                        self.addfacts(child, lineno)

