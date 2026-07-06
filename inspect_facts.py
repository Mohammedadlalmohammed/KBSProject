import collections
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping
from experta import *
from ast_engine.core import ASTFactExtractor
e = ASTFactExtractor()
e.reset()
e.declare(Fact(sourceCode='print(1)'))
e.run()
for f in e.facts.values():
    print(f.as_dict())
