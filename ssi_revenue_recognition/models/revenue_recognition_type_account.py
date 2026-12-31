# Copyright 2022 OpenSynergy Indonesia
# Copyright 2022 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.osv import expression


class RevenueRecognitionTypeAccount(models.Model):
    """
    One default WIP/expense account mapping line of a
    ``revenue_recognition_type``. Copied onto a new
    ``revenue_recognition`` document's ``account_ids`` when the type
    is selected (see ``revenue_recognition.onchange_account_ids``).
    """

    _name = "revenue_recognition_type_account"
    _description = "Revenue Recognition Type Account Mapping"

    type_id = fields.Many2one(
        string="Type",
        comodel_name="revenue_recognition_type",
        required=True,
        ondelete="cascade",
    )
    wip_account_id = fields.Many2one(
        string="WIP Account",
        comodel_name="account.account",
        required=True,
        ondelete="restrict",
    )
    expense_account_id = fields.Many2one(
        string="Expense Account",
        comodel_name="account.account",
        required=True,
        ondelete="restrict",
    )

    def name_get(self):
        """Display the line as ``<parent name> - <WIP account>``.

        The model has no ``name`` field, so the display name is built
        from the parent record and ``wip_account_id``.

        :return: list of ``(id, display name)`` tuples
        """
        result = []
        for record in self:
            name = "%s - %s" % (
                record.type_id.name or "/",
                record.wip_account_id.display_name,
            )
            result.append((record.id, name))
        return result

    @api.model
    def _name_search(
        self, name="", args=None, operator="ilike", limit=100, name_get_uid=None
    ):
        """Search by parent name or by WIP account code or name.

        Empty search terms and negative operators fall back to the
        standard behaviour.

        :param name: text typed by the user
        :param args: additional search domain
        :param operator: domain operator used to match ``name``
        :param limit: maximum number of records
        :param name_get_uid: user used to check access rights
        :return: ids (or query) of the matching records
        """
        if not name or operator in expression.NEGATIVE_TERM_OPERATORS:
            return super()._name_search(
                name,
                args=args,
                operator=operator,
                limit=limit,
                name_get_uid=name_get_uid,
            )
        domain = [
            "|",
            "|",
            ("type_id.name", operator, name),
            ("wip_account_id.code", operator, name),
            ("wip_account_id.name", operator, name),
        ]
        return self._search(
            expression.AND([domain, args or []]),
            limit=limit,
            access_rights_uid=name_get_uid,
        )
