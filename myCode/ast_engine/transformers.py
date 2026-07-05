import ast
from ast import FunctionDef, arg

class CleanCodeTransformer(ast.NodeTransformer):
    def __init__(self, decisions):
        self.decisions = decisions

    def visit_FunctionDef(self, node: FunctionDef):
        if node.name != self.decisions:
            return node
        node.args.args = [arg("dto")]
        return node
