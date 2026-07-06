from experta import MATCH, Fact, Rule

class ScoreRules:
    @Rule(
        Fact(tree=MATCH.tree),
        salience=-10
    )
    def calculate_score(self, tree):
        total_penalty = 0
        for fact in self.facts.values():
            if "action" in fact:
                total_penalty += fact.get("penalty", 5)
        score = max(0, 100 - total_penalty)
        self.declare(Fact(clean_code_score=score))
