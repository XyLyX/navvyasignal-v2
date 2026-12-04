import unittest
from v3_core.eligibility import assess_candidate
from v3_core.policy import Decision

class EligibilityTests(unittest.TestCase):
    def test_unclassified(self):
        self.assertEqual(assess_candidate("Headline", ["https://www.ecb.europa.eu/a"], verified=True).decision, Decision.MANUAL_REVIEW)
    def test_same_owner(self):
        self.assertEqual(assess_candidate("Headline", ["https://www.ecb.europa.eu/a","https://ecb.europa.eu/b"], verified=True, reviewed_categories=[], corroboration_reviewed=True, disputed=False).decision, Decision.MANUAL_REVIEW)
    def test_sensitive(self):
        self.assertEqual(assess_candidate("Headline", ["https://www.ecb.europa.eu/a","https://www.federalreserve.gov/b"], verified=True, reviewed_categories=["conflict"], corroboration_reviewed=True, disputed=False).decision, Decision.MANUAL_REVIEW)
    def test_unknown_owner(self):
        self.assertEqual(assess_candidate("Headline", ["https://example.com/a","https://www.ecb.europa.eu/b"], verified=True, reviewed_categories=[], corroboration_reviewed=True, disputed=False).decision, Decision.MANUAL_REVIEW)
    def test_reviewed_independent(self):
        self.assertEqual(assess_candidate("Headline", ["https://www.ecb.europa.eu/a","https://www.federalreserve.gov/b"], verified=True, reviewed_categories=[], corroboration_reviewed=True, disputed=False).decision, Decision.AUTO_ELIGIBLE)
    def test_excluded(self):
        self.assertEqual(assess_candidate("Headline", [], excluded=True).decision, Decision.REJECTED)
