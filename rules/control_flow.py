"""
قواعد التحكم والمنطق (Control Flow & Logic) - 10 قواعد.
R31: Deep Nesting  |  R32: Else After Return
R33: Else After Break/Continue  |  R34: Unnecessary Elif After Return
R35: Boolean Explicit Comparison  |  R36: Length Explicit Comparison
R37: Complex Boolean Logic  |  R38: Not-In Operator Antipattern
R39: Collapsible Nested Ifs  |  R40: None Explicit Comparison
"""
import collections
if not hasattr(collections, "Mapping"):
    import collections.abc
    collections.Mapping = collections.abc.Mapping

from experta import MATCH, TEST, Rule

from core.facts import CodeFact, RuleViolation


class ControlFlowRules:
    """
    مجموعة قواعد التحكم (Control Flow) وتداخل الشروط.
    تحتوي على 10 قواعد (R31 إلى R40).
    """

    # ───────────────────────────────────────────────────────────
    #  R31: Deep Nesting (> 3 مستويات)
    # ───────────────────────────────────────────────────────────
    @Rule(
        CodeFact(node_type="function", name=MATCH.name, nesting_depth=MATCH.depth),
        TEST(lambda depth: depth > 3),
    )
    def rule_31_deep_nesting(self, name: str, depth: int) -> None:
        """تحذير عند تجاوز عمق التداخل 3 مستويات."""
        self.declare(RuleViolation(penalty=15))
        self.decisions.append({
            "func_name": name,
            "level": "High",
            "violation": f"R31: Deep Nesting ({depth} levels)",
            "action": "APPLY_GUARD_CLAUSES",
            "strategy": (
                f"الدالة '{name}' تحتوي على تداخل بعمق {depth} مستويات. "
                "استخدم Guard Clauses (Early Return) لتقليل التداخل: "
                "if not condition: return بدلاً من if condition: (كود متداخل)."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R32: Else After Return
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_else_after_return=True))
    def rule_32_else_after_return(self, name: str) -> None:
        """تحذير عند استخدام else بعد return."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R32: Else After Return in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تستخدم else بعد return وهو غير ضروري. "
                "بعد return، الكود التالي لن يُنفذ في نفس المسار. "
                "أزل else واكتب الكود مباشرة."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R34: Unnecessary elif After Return
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_elif_after_return=True))
    def rule_34_elif_after_return(self, name: str) -> None:
        """تحذير عند استخدام elif بعد return."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R34: Unnecessary elif After Return in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تستخدم elif بعد if ينتهي بـ return. "
                "يمكن تبسيطها باستخدام if مستقل: if cond1: return x ← ثم → if cond2: ..."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R35: Boolean Explicit Comparison (x == True)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_bool_comp=True))
    def rule_35_bool_explicit_comparison(self, name: str) -> None:
        """تحذير عند مقارنة البوليان بشكل صريح."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R35: Explicit Boolean Comparison in '{name}'",
            "action": "NONE",
            "strategy": (
                "تجنب مقارنة البوليان بشكل صريح. "
                "استخدم if x: بدلاً من if x == True: "
                "واستخدم if not x: بدلاً من if x == False:."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R36: Length Explicit Comparison (len(x) > 0)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_len_check=True))
    def rule_36_len_explicit_comparison(self, name: str) -> None:
        """تحذير عند مقارنة len() بالصفر."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R36: Explicit Length Comparison in '{name}'",
            "action": "NONE",
            "strategy": (
                "تجنب if len(lst) > 0 أو if len(lst) == 0. "
                "استخدم if lst: للتحقق من عدم الفراغ، و if not lst: للتحقق من الفراغ. "
                "هذا هو النمط البايثوني (Pythonic)."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R37: Complex Boolean Logic (> 3 مشغلات)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_complex_boolean=True))
    def rule_37_complex_boolean_logic(self, name: str) -> None:
        """تحذير عند تعقيد الشروط البوليانية."""
        self.declare(RuleViolation(penalty=10))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R37: Complex Boolean Logic in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تحتوي على شرط بأكثر من 3 مشغلات and/or. "
                "استخرج الشروط المعقدة إلى متغيرات وصفية أو دوال مساعدة: "
                "is_eligible = age > 18 and has_license and not is_suspended."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R38: Not-In Antipattern (not x in y)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_not_in_antipattern=True))
    def rule_38_not_in_antipattern(self, name: str) -> None:
        """تحذير عند استخدام not x in y بدلاً من x not in y."""
        self.declare(RuleViolation(penalty=3))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R38: Not-In Antipattern in '{name}'",
            "action": "NONE",
            "strategy": (
                "استخدم x not in y بدلاً من not x in y. "
                "الصيغة الأولى أوضح وأكثر قراءة وهي النمط البايثوني الصحيح."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R39: Collapsible Nested Ifs
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_collapsible_ifs=True))
    def rule_39_collapsible_ifs(self, name: str) -> None:
        """تحذير عند وجود if داخل if يمكن دمجهما بـ and."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Low",
            "violation": f"R39: Collapsible Nested Ifs in '{name}'",
            "action": "NONE",
            "strategy": (
                f"الدالة '{name}' تحتوي على if متداخلة يمكن دمجها. "
                "بدلاً من: if a: ← if b: ← ... "
                "استخدم: if a and b: ← ..."
            ),
        })

    # ───────────────────────────────────────────────────────────
    #  R40: None Explicit Comparison (x == None)
    # ───────────────────────────────────────────────────────────
    @Rule(CodeFact(node_type="function", name=MATCH.name, has_none_comp=True))
    def rule_40_none_explicit_comparison(self, name: str) -> None:
        """تحذير عند مقارنة None بـ == أو !=."""
        self.declare(RuleViolation(penalty=5))
        self.decisions.append({
            "func_name": name,
            "level": "Medium",
            "violation": f"R40: Explicit None Comparison in '{name}'",
            "action": "NONE",
            "strategy": (
                "لمقارنة None يجب استخدام is None أو is not None "
                "بدلاً من == None أو != None. "
                "هذا لأن == يمكن تجاوزها بـ __eq__، لكن is تقارن الهوية مباشرة."
            ),
        })
