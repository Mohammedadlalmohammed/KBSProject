import collections
if not hasattr(collections, "Mapping"):
    import collections.abc

    collections.Mapping = collections.abc.Mapping
from experta import MATCH, NOT, Fact, KnowledgeEngine, Rule, AS, OR, DefFacts, TEST

from core.facts import CodeFact, RuleViolation


class PythonicIdiomsRules:
    """
    قواعد המمارسات البايثونية (Pythonic Idioms).
    """

    # يمكن مستقبلاً إضافة قواعد مثل range_len, dict_keys وغيرها هنا إذا تم تفعيلها كلياً في extractor
    # هذا يترك المجال للتوسعة بناءً على الحقائق المستخرجة
    pass
