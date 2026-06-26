import ast
import collections

if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import (
    MATCH,
    NOT,
    Fact,
    KnowledgeEngine,
    Rule,
    AS,
    OR,
    DefFacts,
    TEST,
    Field,
)


# =====================================================================
# الطبقة 1: تعريف الحقائق المجردة (Code Facts)
# =====================================================================
class CodeFact(Fact):
    """حقيقة برمجية تمثل خصائص الدالة المستخرجة"""

    pass


class RuleViolation(Fact):
    """حقيقة تسجل الانتهاكات لخصم النقاط في النهاية"""

    pass


# =====================================================================
# الطبقة 2: العقل الخبير (Inference Engine) - منفصل تماماً
# =====================================================================
class CleanCodeExpertEngine(KnowledgeEngine):
    def __init__(self):
        super().__init__()
        self.decisions = []
        self.score = 100  # التقييم يبدأ من 100

    # 1. قاعدة: كثرة الوسائط (Too Many Parameters) - من الصورة
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, args_count=MATCH.c),
        TEST(lambda c: c > 4),
    )
    def rule_too_many_args(self, id, name, c):
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "violation": "Too Many Parameters",
                "strategy": "Introduce Parameter Object",
                "action": "COMPRESS_ARGS",
                "level": "High",
            }
        )

    # 2. قاعدة: التداخل العميق (Deep Nesting / Arrow Anti-Pattern) - من الصورة
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, nesting_depth=MATCH.depth),
        TEST(lambda depth: depth > 3),
    )
    def rule_deep_nesting(self, id, name, depth):
        self.declare(RuleViolation(penalty=20))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "violation": f"Deep Nesting (Depth: {depth})",
                "strategy": "Replace Nested Conditions with Guard Clauses",
                "action": "APPLY_GUARD_CLAUSES",
                "level": "High",
            }
        )

    # 3. قاعدة: تعدد المسؤوليات (Multiple Responsibilities) - من الصورة
    @Rule(
        CodeFact(node_id=MATCH.id, func_name=MATCH.name, concerns_count=MATCH.concerns),
        TEST(lambda concerns: concerns > 2),
    )
    def rule_multiple_responsibilities(self, id, name, concerns):
        self.declare(RuleViolation(penalty=15))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "violation": f"Multiple Responsibilities ({concerns} concerns)",
                "strategy": "Extract Method & Apply SRP",
                "action": "EXTRACT_METHOD_WARNING",
                "level": "Medium",
            }
        )

    # 4. قاعدة (إضافية من المرجع): الأرقام السحرية (Magic Numbers)
    @Rule(CodeFact(node_id=MATCH.id, func_name=MATCH.name, has_magic_numbers=True))
    def rule_magic_numbers(self, id, name):
        self.declare(RuleViolation(penalty=10))
        self.decisions.append(
            {
                "node_id": id,
                "func_name": name,
                "violation": "Magic Numbers Detected",
                "strategy": "Replace numbers with Named Constants",
                "action": "MAGIC_NUMBER_WARNING",
                "level": "Medium",
            }
        )

    # حساب التقييم النهائي
    @Rule(RuleViolation(penalty=MATCH.p))
    def calculate_score(self, p):
        self.score -= p


# =====================================================================
# الطبقة 3: مستخرج الحقائق (AST Analyzer)
# =====================================================================
class ASTFactExtractor(ast.NodeVisitor):
    def __init__(self):
        self.facts_list = []
        self.registry = {}

    def _get_nesting_depth(self, node, current_depth=0):
        """دالة عودية (Recursive) لحساب أقصى عمق تداخل للشروط والحلقات"""
        max_depth = current_depth
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                depth = self._get_nesting_depth(child, current_depth + 1)
                max_depth = max(max_depth, depth)
            else:
                max_depth = max(
                    max_depth, self._get_nesting_depth(child, current_depth)
                )
        return max_depth

    def visit_FunctionDef(self, node):
        n_id = id(node)
        self.registry[n_id] = node

        args_count = len(node.args.args)
        nesting_depth = self._get_nesting_depth(node)

        # استخراج الاهتمامات (Concerns) واستدعاءات الدوال
        calls = [n for n in ast.walk(node) if isinstance(n, ast.Call)]
        concerns = set()
        concern_keywords = [
            "validate",
            "save",
            "send",
            "email",
            "update",
            "archive",
            "notify",
            "create",
        ]
        for call in calls:
            if isinstance(call.func, ast.Name):
                for kw in concern_keywords:
                    if kw in call.func.id:
                        concerns.add(kw)

        # استخراج الأرقام السحرية (أرقام غير 0 و 1)
        has_magic = any(
            isinstance(n, ast.Constant)
            and isinstance(n.value, (int, float))
            and n.value not in [0, 1]
            for n in ast.walk(node)
        )

        self.facts_list.append(
            {
                "node_id": n_id,
                "func_name": node.name,
                "args_count": args_count,
                "nesting_depth": nesting_depth,
                "calls_count": len(calls),
                "concerns_count": len(concerns),
                "has_magic_numbers": has_magic,
            }
        )
        self.generic_visit(node)


# =====================================================================
# الطبقة 4: منفذ التعديلات (AST Refactorer)
# =====================================================================
class ASTCodeRefactorer(ast.NodeTransformer):
    def __init__(self, node_registry, decisions):
        self.registry = node_registry
        self.actions_map = {}
        for d in decisions:
            self.actions_map.setdefault(d["node_id"], []).append(d["action"])

    def flatten_nested_ifs(self, statements):
        """تحويل الشروط المتداخلة إلى Guard Clauses"""
        guard_clauses = []
        inner_body = statements

        while (
            len(inner_body) > 0
            and isinstance(inner_body[0], ast.If)
            and not inner_body[0].orelse
        ):
            if_node = inner_body[0]
            # بناء الشرط العكسي: if not condition: return
            inverted_test = ast.UnaryOp(op=ast.Not(), operand=if_node.test)
            guard = ast.If(test=inverted_test, body=[ast.Return(value=None)], orelse=[])
            guard_clauses.append(guard)
            inner_body = if_node.body

        return guard_clauses + inner_body

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        nid = id(node)

        if nid in self.actions_map:
            actions = self.actions_map[nid]

            # تطبيق إدخال كائن الوسائط المجمع
            if "COMPRESS_ARGS" in actions:
                node.args = ast.arguments(
                    posonlyargs=[],
                    args=[ast.arg(arg="claim_request")],
                    kwonlyargs=[],
                    kw_defaults=[],
                    defaults=[],
                )

            # تطبيق Guard Clauses (فك التداخل)
            if "APPLY_GUARD_CLAUSES" in actions:
                node.body = self.flatten_nested_ifs(node.body)

        return node


# =====================================================================
# المايسترو (مدير خط الأنابيب)
# =====================================================================
def clean_code_advisor(source_code: str):
    tree = ast.parse(source_code)

    # 1. التحليل
    extractor = ASTFactExtractor()
    extractor.visit(tree)

    # 2. الاستدلال المنطقي
    engine = CleanCodeExpertEngine()
    engine.reset()
    for fact in extractor.facts_list:
        engine.declare(CodeFact(**fact))
    engine.run()

    # 3. طباعة التقرير
    print("=" * 60)
    print(f"📊 Clean Code Score: {engine.score} / 100")
    print("=" * 60)
    print("⚠️ Problems Detected & Strategies:")
    for dec in engine.decisions:
        print(f" - [{dec['level']}] {dec['violation']}")
        print(f"   Strategy: {dec['strategy']}")

    # 4. إعادة الهيكلة
    refactorer = ASTCodeRefactorer(extractor.registry, engine.decisions)
    cleaned_tree = refactorer.visit(tree)
    ast.fix_missing_locations(cleaned_tree)

    return ast.unparse(cleaned_tree)


# =====================================================================
# التجربة على الكود الموجود في صورتك
# =====================================================================
input_code = """
def process_claim(claim, user, company, policy, coverage, start_date, end_date):
    if claim:
        if user:
            if policy:
                if coverage:
                    if claim.amount > 1000:
                        validate_claim(claim)
                        save_claim(claim)
                        send_email(user)
                        generate_report(claim)
                        update_dashboard(claim)
                        archive_claim(claim)
                        notify_manager(claim)
                        create_audit_record(claim)
"""

print("Source Code (Input):", input_code)
clean_result = clean_code_advisor(input_code)

print("\n" + "=" * 60)
print("✅ Refactored Code (Snippet):")
print("=" * 60)
print(clean_result)
