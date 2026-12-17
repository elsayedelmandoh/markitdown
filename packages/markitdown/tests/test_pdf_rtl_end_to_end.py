"""Arabic/RTL end-to-end: a real PDF through the converter.

The unit tests in test_pdf_rtl.py exercise the two helpers directly. This
module converts tests/test_files/arabic_visual_order.pdf, which stores a
shaped, right-to-left line the way a PDF producer draws it, and checks what
the converter returns for it.
"""

import io
import os

from markitdown import StreamInfo
from markitdown.converters import PdfConverter

TEST_FILES_DIR = os.path.join(os.path.dirname(__file__), "test_files")

# Logical order of the line stored in arabic_visual_order.pdf.
LOGICAL_AUCTION_DATE = (
    "\u062a\u0627\u0631\u064a\u062e \u0627\u0644\u0645\u0632\u0627\u062f"
)
# A presentation-form code point from the stored line. None of it should
# survive the conversion.
PRESENTATION_FORM_MARKER = "\ufea9"


class TestVisualOrderPdf:
    def test_visual_order_pdf_becomes_logical_arabic(self):
        path = os.path.join(TEST_FILES_DIR, "arabic_visual_order.pdf")
        with open(path, "rb") as file:
            result = PdfConverter().convert(
                io.BytesIO(file.read()), StreamInfo(extension=".pdf")
            )
        assert LOGICAL_AUCTION_DATE in result.text_content
        assert PRESENTATION_FORM_MARKER not in result.text_content
