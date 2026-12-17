"""Arabic/RTL PDF post-processing: presentation forms and visual order.

Fixtures use explicit escapes so the tests are encoding-proof. The
presentation-form strings below are the shaped glyphs a PDF producer
emits, in visual (left-to-right) extraction order.
"""

from markitdown.converters._pdf_converter import (
    _normalize_arabic_presentation_forms,
    _normalize_rtl_pdf_text,
)

# Visual-order shaped glyphs for the logical word "سلام" (salaam).
VISUAL_SALAAM = "\ufee1\ufe8d\ufedf\ufeb3"
# Visual-order shaped glyphs for "المزاد" and "تاريخ", in that token order,
# as extracted from a line whose logical order is "تاريخ المزاد".
VISUAL_AUCTION_DATE = (
    "\ufea9\ufe8d\ufeaf\ufee1\ufedf\ufe8d"
    " "
    "\ufea5\ufef1\ufead\ufe8d\ufe95"
)
# Visual-order shaped glyphs for "رقم" (number).
VISUAL_NUMBER_WORD = "\ufee1\ufed5\ufead"


class TestArabicPresentationForms:
    def test_presentation_forms_become_standard_letters(self):
        assert _normalize_arabic_presentation_forms("\ufe8d\ufe8f") == "اب"

    def test_ligatures_expand(self):
        assert _normalize_arabic_presentation_forms("\ufefc") == "لا"
        assert _normalize_arabic_presentation_forms("\ufdf2") == "الله"

    def test_other_text_is_unchanged(self):
        text = "Hello سلام 604 https://example.com"
        assert _normalize_arabic_presentation_forms(text) == text


class TestVisualRtlReconstruction:
    def test_visual_word_becomes_logical(self):
        assert _normalize_rtl_pdf_text(VISUAL_SALAAM) == "سلام"

    def test_visual_line_becomes_logical(self):
        assert _normalize_rtl_pdf_text(VISUAL_AUCTION_DATE) == "تاريخ المزاد"

    def test_number_token_stays_intact_and_moves(self):
        visual = f"604 {VISUAL_NUMBER_WORD}"
        assert _normalize_rtl_pdf_text(visual) == "رقم 604"

    def test_url_token_stays_byte_for_byte_intact(self):
        visual = f"https://example.com {VISUAL_SALAAM}"
        assert _normalize_rtl_pdf_text(visual) == "سلام https://example.com"

    def test_table_cells_normalize_without_changing_cell_order(self):
        visual = f"| {VISUAL_SALAAM} | 604 |"
        assert _normalize_rtl_pdf_text(visual) == "| سلام | 604 |"

    def test_presentation_form_in_ltr_line_only_normalizes(self):
        assert _normalize_rtl_pdf_text("Form \ufe8d") == "Form ا"


class TestLogicalTextIsUnchanged:
    def test_logical_arabic_is_unchanged(self):
        text = "تاريخ المزاد قطعة رقم 604 شمالا"
        assert _normalize_rtl_pdf_text(text) == text

    def test_egyptian_dialect_spelling_is_unchanged(self):
        text = "إزيك عامل إيه النهارده"
        assert _normalize_rtl_pdf_text(text) == text

    def test_english_is_unchanged(self):
        text = "Auction date: 2026-12-17, plot 604"
        assert _normalize_rtl_pdf_text(text) == text

    def test_mixed_logical_line_is_unchanged(self):
        text = "الموقع https://example.com ورقم 604"
        assert _normalize_rtl_pdf_text(text) == text
