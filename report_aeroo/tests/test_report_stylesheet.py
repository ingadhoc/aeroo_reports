from base64 import b64encode

from odoo.tests import TransactionCase


class TestReportStylesheet(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.parser = cls.env["report.report_aeroo.abstract"]
        cls.styles = b"odt stylesheet"
        cls.stylesheet = cls.env["report.stylesheets"].create(
            {"name": "Aeroo test stylesheet", "report_styles": b64encode(cls.styles)}
        )

    def _report(self, styles_mode, stylesheet=False):
        return self.env["ir.actions.report"].new({"styles_mode": styles_mode, "stylesheet_id": stylesheet})

    def test_no_stylesheet_falls_back_to_template_styles(self):
        """An empty mode or a mode without a stylesheet file must not break the render"""
        empty_stylesheet = self.env["report.stylesheets"].create({"name": "Aeroo empty stylesheet"})
        self.env.company.stylesheet_id = False
        for report in (
            self._report(False),
            self._report("default", self.stylesheet),
            self._report("global"),
            self._report("specified"),
            self._report("specified", empty_stylesheet),
        ):
            self.assertIsNone(self.parser.get_stylesheet(report))

    def test_stylesheet_by_mode(self):
        self.env.company.stylesheet_id = self.stylesheet
        self.assertEqual(self.parser.get_stylesheet(self._report("global")), self.styles)
        self.assertEqual(self.parser.get_stylesheet(self._report("specified", self.stylesheet)), self.styles)
