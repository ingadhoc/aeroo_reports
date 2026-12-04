import warnings

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestReportRender(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.report = cls.env.ref("report_aeroo.aeroo_sample_report_id", raise_if_not_found=False)
        if cls.report:
            # odt -> odt needs no conversion, so it does not call the Aeroo DOCS server
            cls.report.out_format = cls.env.ref("report_aeroo.report_mimetypes_odt_odt")
        # One lang everywhere: setLang with another lang assigns env.context, read-only in 19.0
        cls.env.user.lang = "en_US"
        cls.env.company.partner_id.lang = "en_US"
        cls.partners = cls.env["res.partner"].create(
            [{"name": "Aeroo test 1", "lang": "en_US"}, {"name": "Aeroo test 2", "lang": "en_US"}]
        )

    def _render(self, partner):
        # A real request always carries the lang in the context; same context -> same env
        report_model = self.env["ir.actions.report"].with_context(lang="en_US")
        # genshi (third party) emits DeprecationWarning on Python 3.14
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            return report_model._render_aeroo(self.report.report_name, partner.ids)

    def test_render_twice_in_same_env(self):
        """Several renders in one request share the same env, as in a mass mail"""
        if not self.report:
            self.skipTest("Aeroo sample report (demo data) not loaded")
        for partner in self.partners:
            content, _mime = self._render(partner)[:2]
            self.assertTrue(content)
