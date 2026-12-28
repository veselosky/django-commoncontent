from django.core.paginator import Paginator
from django.template import loader
from django.test import TestCase
from django.urls import reverse


class TestSkipLink(TestCase):
    def test_skip_link_targets_all_content(self):
        for view in ("home_page", "login"):
            with self.subTest(view=view):
                response = self.client.get(reverse(view))
                self.assertContains(
                    response,
                    '<a class="visually-hidden-focusable" href="#main-content">'
                    "Skip to main content</a>",
                    html=True,
                )
                page = response.content.decode()
                self.assertLess(
                    page.index('href="#main-content"'), page.index('href="/"')
                )
                self.assertEqual(page.count("<main"), 1)
                start = page.index('<main id="main-content" tabindex="-1">')
                main = page[start : page.index("</main>")]
                self.assertIn('class="precontent', main)
                self.assertIn('class="postcontent', main)


class TestPaginationTemplate(TestCase):
    "Test various outputs of the pagination template."

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pager = loader.get_template("commoncontent/includes/pagination.html")
        cls.object_list = "abcdefghijklmnopqrstuvwxyz"

    def test_no_other_pages(self):
        "When only one page, should render as empty"
        pn = Paginator(self.object_list, per_page=50)
        output = self.pager.render({"paginator": pn, "page_obj": pn.get_page(1)})
        self.assertEqual(output.strip(), "")

    def test_no_previous(self):
        "When no previous page, should render first and previous as disabled (not links)"
        pn = Paginator(self.object_list, per_page=7)
        output = self.pager.render({"paginator": pn, "page_obj": pn.get_page(1)})
        # Current page should be marked active and aria-current, and not a link
        self.assertInHTML(
            '<li class="page-item active" aria-current="page"><span class="page-link">1</span></li>',
            output,
        )
        # Previous should be a span, not a link
        self.assertInHTML(
            """<span class="page-link"><span aria-hidden="true">&lt;</span> Previous </span>""",
            output,
        )
        # First should be a span, not a link
        self.assertInHTML(
            """<span class="page-link"><span aria-hidden="true">&laquo;</span> First </span>""",
            output,
        )
        # Next should be a link to page 2
        self.assertInHTML(
            """<a class="page-link" rel="next" href="page_2.html"> Next <span aria-hidden="true">&gt;</span></a>""",
            output,
        )
        # Last should be a link to page 4
        self.assertInHTML(
            """<a class="page-link" href="page_4.html"> Last <span aria-hidden="true">&raquo;</span></a>""",
            output,
        )

    def test_no_next(self):
        "When no previous page, should render first and previous as disabled (not links)"
        pn = Paginator(self.object_list, per_page=7)
        output = self.pager.render({"paginator": pn, "page_obj": pn.get_page(4)})
        # Current page should be marked active and aria-current, and not a link
        self.assertInHTML(
            '<li class="page-item active" aria-current="page"><span class="page-link">4</span></li>',
            output,
        )
        # First should be a link to page 1 (the current directory index.html)
        self.assertInHTML(
            """<a class="page-link" href="./"><span aria-hidden="true">&laquo;</span> First </a>""",
            output,
        )
        # Previous should be a link to page 3
        self.assertInHTML(
            """<a class="page-link" rel="prev" href="page_3.html"><span aria-hidden="true">&lt;</span> Previous </a>""",
            output,
        )
        # Next should be a span, not a link
        self.assertInHTML(
            """<span class="page-link"> Next <span aria-hidden="true">&gt;</span></span>""",
            output,
        )
        # Last should be a span, not a link
        self.assertInHTML(
            """<span class="page-link"> Last <span aria-hidden="true">&raquo;</span></span>""",
            output,
        )

    def test_many_pages(self):
        "When no previous page, should render first and previous as disabled (not links)"
        pn = Paginator(self.object_list, per_page=1)
        output = self.pager.render({"paginator": pn, "page_obj": pn.get_page(13)})
        # Current page should be marked active and aria-current, and not a link
        self.assertInHTML(
            '<li class="page-item active" aria-current="page"><span class="page-link">13</span></li>',
            output,
        )
        # First should be a link to page 1
        self.assertInHTML(
            """<a class="page-link" href="./"><span aria-hidden="true">&laquo;</span> First </a>""",
            output,
        )
        # Previous should be a link to page 12
        self.assertInHTML(
            """<a class="page-link" rel="prev" href="page_12.html"><span aria-hidden="true">&lt;</span> Previous </a>""",
            output,
        )
        # Next should be a link to page 14
        self.assertInHTML(
            """<a class="page-link" rel="next" href="page_14.html"> Next <span aria-hidden="true">&gt;</span></a>""",
            output,
        )
        # Last should be a link to page 26
        self.assertInHTML(
            """<a class="page-link" href="page_26.html"> Last <span aria-hidden="true">&raquo;</span></a>""",
            output,
        )
        # Some pages should have been elided from the link list
        self.assertInHTML(
            '<li class="page-item disabled"><span class="page-link">…</span></li>',
            output,
        )
