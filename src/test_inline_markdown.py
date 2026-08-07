import unittest

from inline_markdown import (
    extract_markdown_images,
    extract_markdown_links,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
)
from textnode import TextNode, TextType


class TestSplitNodesDelimiter(unittest.TestCase):
    def test_code(self):
        node = TextNode(
            "This is text with a `code block` word",
            TextType.TEXT,
        )

        result = split_nodes_delimiter(
            [node],
            "`",
            TextType.CODE,
        )

        expected = [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" word", TextType.TEXT),
        ]

        self.assertEqual(result, expected)

    def test_bold(self):
        node = TextNode(
            "This is **bold** text",
            TextType.TEXT,
        )

        result = split_nodes_delimiter(
            [node],
            "**",
            TextType.BOLD,
        )

        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ]

        self.assertEqual(result, expected)

    def test_italic(self):
        node = TextNode(
            "This is _italic_ text",
            TextType.TEXT,
        )

        result = split_nodes_delimiter(
            [node],
            "_",
            TextType.ITALIC,
        )

        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" text", TextType.TEXT),
        ]

        self.assertEqual(result, expected)

    def test_multiple_delimited_sections(self):
        node = TextNode(
            "Use `code one` and `code two`",
            TextType.TEXT,
        )

        result = split_nodes_delimiter(
            [node],
            "`",
            TextType.CODE,
        )

        expected = [
            TextNode("Use ", TextType.TEXT),
            TextNode("code one", TextType.CODE),
            TextNode(" and ", TextType.TEXT),
            TextNode("code two", TextType.CODE),
        ]

        self.assertEqual(result, expected)

    def test_preserves_non_text_nodes(self):
        bold_node = TextNode("already bold", TextType.BOLD)

        result = split_nodes_delimiter(
            [bold_node],
            "`",
            TextType.CODE,
        )

        self.assertEqual(result, [bold_node])

    def test_no_delimiter(self):
        node = TextNode("ordinary text", TextType.TEXT)

        result = split_nodes_delimiter(
            [node],
            "`",
            TextType.CODE,
        )

        self.assertEqual(
            result,
            [TextNode("ordinary text", TextType.TEXT)],
        )

    def test_unmatched_delimiter(self):
        node = TextNode(
            "This has an `unclosed code section",
            TextType.TEXT,
        )

        with self.assertRaises(ValueError):
            split_nodes_delimiter(
                [node],
                "`",
                TextType.CODE,
            )


class TestExtractMarkdown(unittest.TestCase):
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an "
            "![image](https://i.imgur.com/zjjcJKZ.png)"
        )

        self.assertListEqual(
            [("image", "https://i.imgur.com/zjjcJKZ.png")],
            matches,
        )

    def test_extract_multiple_images(self):
        text = (
            "This is ![rick roll](https://i.imgur.com/aKaOqIh.gif) "
            "and ![obi wan](https://i.imgur.com/fJRm4Vk.jpeg)"
        )

        self.assertListEqual(
            [
                ("rick roll", "https://i.imgur.com/aKaOqIh.gif"),
                ("obi wan", "https://i.imgur.com/fJRm4Vk.jpeg"),
            ],
            extract_markdown_images(text),
        )

    def test_extract_markdown_links(self):
        text = (
            "This is text with a link "
            "[to boot dev](https://www.boot.dev)"
        )

        self.assertListEqual(
            [("to boot dev", "https://www.boot.dev")],
            extract_markdown_links(text),
        )

    def test_extract_multiple_links(self):
        text = (
            "Visit [Boot.dev](https://www.boot.dev) "
            "and [YouTube](https://www.youtube.com/@bootdotdev)"
        )

        self.assertListEqual(
            [
                ("Boot.dev", "https://www.boot.dev"),
                (
                    "YouTube",
                    "https://www.youtube.com/@bootdotdev",
                ),
            ],
            extract_markdown_links(text),
        )

    def test_links_do_not_include_images(self):
        text = (
            "Here is ![an image](https://example.com/image.png) "
            "and [a link](https://example.com)"
        )

        self.assertListEqual(
            [("a link", "https://example.com")],
            extract_markdown_links(text),
        )

    def test_no_matches(self):
        text = "This text contains no links or images."

        self.assertListEqual([], extract_markdown_images(text))
        self.assertListEqual([], extract_markdown_links(text))


def test_split_images(self):
    node = TextNode(
        "This is text with an "
        "![image](https://i.imgur.com/zjjcJKZ.png) "
        "and another "
        "![second image](https://i.imgur.com/3elNhQu.png)",
        TextType.TEXT,
    )

    new_nodes = split_nodes_image([node])

    self.assertListEqual(
        [
            TextNode("This is text with an ", TextType.TEXT),
            TextNode(
                "image",
                TextType.IMAGE,
                "https://i.imgur.com/zjjcJKZ.png",
            ),
            TextNode(" and another ", TextType.TEXT),
            TextNode(
                "second image",
                TextType.IMAGE,
                "https://i.imgur.com/3elNhQu.png",
            ),
        ],
        new_nodes,
    )


def test_split_links(self):
    node = TextNode(
        "This is text with a link "
        "[to boot dev](https://www.boot.dev) "
        "and "
        "[to youtube](https://www.youtube.com/@bootdotdev)",
        TextType.TEXT,
    )

    new_nodes = split_nodes_link([node])

    self.assertListEqual(
        [
            TextNode(
                "This is text with a link ",
                TextType.TEXT,
            ),
            TextNode(
                "to boot dev",
                TextType.LINK,
                "https://www.boot.dev",
            ),
            TextNode(" and ", TextType.TEXT),
            TextNode(
                "to youtube",
                TextType.LINK,
                "https://www.youtube.com/@bootdotdev",
            ),
        ],
        new_nodes,
    )


def test_split_image_only(self):
    node = TextNode(
        "![cat](https://example.com/cat.png)",
        TextType.TEXT,
    )

    self.assertListEqual(
        [
            TextNode(
                "cat",
                TextType.IMAGE,
                "https://example.com/cat.png",
            )
        ],
        split_nodes_image([node]),
    )


def test_split_link_only(self):
    node = TextNode(
        "[Boot.dev](https://www.boot.dev)",
        TextType.TEXT,
    )

    self.assertListEqual(
        [
            TextNode(
                "Boot.dev",
                TextType.LINK,
                "https://www.boot.dev",
            )
        ],
        split_nodes_link([node]),
    )


def test_split_images_no_matches(self):
    node = TextNode("plain text", TextType.TEXT)

    self.assertListEqual(
        [node],
        split_nodes_image([node]),
    )


def test_split_links_no_matches(self):
    node = TextNode("plain text", TextType.TEXT)

    self.assertListEqual(
        [node],
        split_nodes_link([node]),
    )


def test_split_preserves_non_text_nodes(self):
    node = TextNode("already bold", TextType.BOLD)

    self.assertListEqual(
        [node],
        split_nodes_image([node]),
    )
    self.assertListEqual(
        [node],
        split_nodes_link([node]),
    )


def test_text_to_textnodes(self):
    text = (
        "This is **text** with an _italic_ word and a `code block` "
        "and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) "
        "and a [link](https://boot.dev)"
    )

    nodes = text_to_textnodes(text)

    self.assertListEqual(
        [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode(
                "obi wan image",
                TextType.IMAGE,
                "https://i.imgur.com/fJRm4Vk.jpeg",
            ),
            TextNode(" and a ", TextType.TEXT),
            TextNode(
                "link",
                TextType.LINK,
                "https://boot.dev",
            ),
        ],
        nodes,
    )


def test_text_to_textnodes_plain_text(self):
    nodes = text_to_textnodes("Just plain text")

    self.assertListEqual(
        [TextNode("Just plain text", TextType.TEXT)],
        nodes,
    )


def test_text_to_textnodes_multiple_same_types(self):
    nodes = text_to_textnodes(
        "**first** normal **second** and `one` then `two`"
    )

    self.assertListEqual(
        [
            TextNode("first", TextType.BOLD),
            TextNode(" normal ", TextType.TEXT),
            TextNode("second", TextType.BOLD),
            TextNode(" and ", TextType.TEXT),
            TextNode("one", TextType.CODE),
            TextNode(" then ", TextType.TEXT),
            TextNode("two", TextType.CODE),
        ],
        nodes,
    )


def test_text_to_textnodes_invalid_markdown(self):
    with self.assertRaises(ValueError):
        text_to_textnodes("This has **unclosed bold text")


if __name__ == "__main__":
    unittest.main()
