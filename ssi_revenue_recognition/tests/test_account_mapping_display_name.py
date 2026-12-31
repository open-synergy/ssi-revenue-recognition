# Copyright 2027 OpenSynergy Indonesia
# Copyright 2027 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestAccountMappingDisplayName(YamlTransactionCase):
    """Cover display name and search of the two account mapping models.

    Neither ``revenue_recognition_type_account`` nor
    ``revenue_recognition_account`` has a ``name`` field, so both
    override ``name_get`` and ``_name_search``.

    Pure Python -- trigger P1 (L-01: a YAML ``call`` step discards the
    return value of ``name_get``/``name_search``).
    """

    def setUp(self):
        """Create one mapping line of a ``revenue_recognition`` document.

        :return: nothing; stores the fixture records on ``self``
        """
        super().setUp()
        self.type_line = self.env.ref(
            "ssi_revenue_recognition.revenue_recognition_type_account_demo1"
        )
        liability = self.env.ref("account.data_account_type_current_liabilities")
        expense = self.env.ref("account.data_account_type_expenses")
        self.wip_account = self.env["account.account"].create(
            {
                "name": "Test WIP Mapping 102",
                "code": "TWIP102",
                "user_type_id": liability.id,
            }
        )
        expense_account = self.env["account.account"].create(
            {
                "name": "Test Expense Mapping 102",
                "code": "TEXP102",
                "user_type_id": expense.id,
            }
        )
        source_account = self.env["account.analytic.account"].create(
            {"name": "Test Source AA - Mapping 102"}
        )
        obligation = self.env["performance_obligation"].create(
            {
                "title": "Test PoB - Mapping 102",
                "source_analytic_account_id": source_account.id,
            }
        )
        partner = self.env["res.partner"].create({"name": "Test Partner - Mapping 102"})
        recognition_type = self.type_line.type_id
        journal = self.env["account.journal"].create(
            {"name": "Test Journal - Mapping 102", "code": "TJ102", "type": "general"}
        )
        self.recognition = self.env["revenue_recognition"].create(
            {
                "type_id": recognition_type.id,
                "partner_id": partner.id,
                "performance_obligation_id": obligation.id,
                "date": "2024-01-31",
                "date_start": "2024-01-01",
                "date_end": "2024-01-31",
                "journal_id": journal.id,
                "unearned_income_account_id": self.wip_account.id,
                "income_account_id": expense_account.id,
            }
        )
        self.recognition_line = self.env["revenue_recognition_account"].create(
            {
                "recognition_id": self.recognition.id,
                "wip_account_id": self.wip_account.id,
                "expense_account_id": expense_account.id,
            }
        )

    def _search_ids(self, record, term):
        """Return the ids found by ``name_search`` for ``term``.

        :param record: recordset of the model to search
        :param term: text typed in the many2one
        :return: list of record ids
        """
        return [result[0] for result in record.name_search(term)]

    def test_type_account_name_get_and_name_search(self):
        """A type mapping line is named and found by its WIP account.

        Pure Python -- trigger P1 (L-01).
        """
        line = self.type_line
        expected = "%s - %s" % (line.type_id.name, line.wip_account_id.display_name)

        self.assertEqual(line.name_get(), [(line.id, expected)])
        self.assertIn(line.id, self._search_ids(line, line.wip_account_id.code))
        self.assertIn(line.id, self._search_ids(line, line.type_id.name))

    def test_recognition_account_name_get_and_name_search(self):
        """A document mapping line is named and found by its WIP account.

        Pure Python -- trigger P1 (L-01).
        """
        line = self.recognition_line
        expected = "%s - %s" % (
            self.recognition.name or "/",
            self.wip_account.display_name,
        )

        self.assertEqual(line.name_get(), [(line.id, expected)])
        self.assertIn(line.id, self._search_ids(line, "TWIP102"))
        self.assertIn(line.id, self._search_ids(line, "Test WIP Mapping 102"))

    def test_name_search_without_match_returns_nothing(self):
        """A term matching no parent or WIP account returns no line.

        Pure Python -- trigger P1 (L-01).
        """
        term = "no-such-mapping-102"

        self.assertFalse(self._search_ids(self.type_line, term))
        self.assertFalse(self._search_ids(self.recognition_line, term))
