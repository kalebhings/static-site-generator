import unittest

from main import extract_title


class TestExtractTitle(unittest.TestCase):
    def test_extract_title(self):
        markdown = "# Hello"

        self.assertEqual(extract_title(markdown), "Hello")

    def test_extract_title_strips_whitespace(self):
        markdown = "#    Tolkien Fan Club   "

        self.assertEqual(
            extract_title(markdown),
            "Tolkien Fan Club",
        )

    def test_extract_title_from_document(self):
        markdown = """
Some introductory text

## Secondary heading

# Main title

More text
"""

        self.assertEqual(extract_title(markdown), "Main title")

    def test_ignores_h2(self):
        markdown = """
## Not the title

### Also not the title
"""

        with self.assertRaises(ValueError):
            extract_title(markdown)

    def test_missing_title(self):
        with self.assertRaises(ValueError):
            extract_title("This document has no heading")


if __name__ == "__main__":
    unittest.main()
