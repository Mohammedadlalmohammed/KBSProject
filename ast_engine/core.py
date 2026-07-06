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
        if hasattr(node, "body") and node.body and isinstance(node.body, list):
            for child in node.body:
                self.addfacts(child, node.lineno)

