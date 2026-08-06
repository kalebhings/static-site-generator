import unittest

from src.htmlnode import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html(self) -> None:
        node = HTMLNode(
            tag="a",
            value="Google",
            props={
                "href": "https://www.google.com",
                "target": "_blank",
            },
        )

        self.assertEqual(
            node.props_to_html(),
            ' href="https://www.google.com" target="_blank"',
        )

    def test_props_to_html_with_none(self) -> None:
        node = HTMLNode(tag="p", value="Hello")

        self.assertEqual(node.props_to_html(), "")

    def test_props_to_html_with_empty_dictionary(self) -> None:
        node = HTMLNode(tag="p", value="Hello", props={})

        self.assertEqual(node.props_to_html(), "")

    def test_node_members(self) -> None:
        child = HTMLNode(value="Child text")
        node = HTMLNode(
            tag="p",
            children=[child],
            props={"class": "paragraph"},
        )

        self.assertEqual(node.tag, "p")
        self.assertIsNone(node.value)
        self.assertEqual(node.children, [child])
        self.assertEqual(node.props, {"class": "paragraph"})

    def test_to_html_not_implemented(self) -> None:
        node = HTMLNode(tag="p", value="Hello")

        with self.assertRaises(NotImplementedError):
            node.to_html()

    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_link(self):
        node = LeafNode(
            "a",
            "Click me!",
            {"href": "https://www.google.com"},
        )
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>',
        )

    def test_leaf_to_html_raw_text(self):
        node = LeafNode(None, "Just some text")
        self.assertEqual(node.to_html(), "Just some text")

    def test_leaf_to_html_with_multiple_props(self):
        node = LeafNode(
            "a",
            "Example",
            {
                "href": "https://example.com",
                "target": "_blank",
            },
        )
        self.assertEqual(
            node.to_html(),
            '<a href="https://example.com" target="_blank">Example</a>',
        )

    def test_leaf_without_value(self):
        node = LeafNode("p", None)

        with self.assertRaises(ValueError):
            node.to_html()

    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])

        self.assertEqual(
            parent_node.to_html(),
            "<div><span>child</span></div>",
        )

    def test_to_html_with_multiple_children(self):
        parent_node = ParentNode(
            "p",
            [
                LeafNode("b", "Bold text"),
                LeafNode(None, "Normal text"),
                LeafNode("i", "italic text"),
                LeafNode(None, "Normal text"),
            ],
        )

        self.assertEqual(
            parent_node.to_html(),
            "<p><b>Bold text</b>Normal text"
            "<i>italic text</i>Normal text</p>",
        )

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])

        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_to_html_with_props(self):
        parent_node = ParentNode(
            "div",
            [LeafNode("span", "child")],
            {"class": "container", "id": "main"},
        )

        self.assertEqual(
            parent_node.to_html(),
            '<div class="container" id="main">'
            "<span>child</span>"
            "</div>",
        )

    def test_parent_without_tag(self):
        parent_node = ParentNode(None, [LeafNode("p", "text")])

        with self.assertRaises(ValueError):
            parent_node.to_html()

    def test_parent_without_children(self):
        parent_node = ParentNode("div", None)

        with self.assertRaises(ValueError):
            parent_node.to_html()

    def test_parent_with_empty_children(self):
        parent_node = ParentNode("div", [])

        self.assertEqual(parent_node.to_html(), "<div></div>")


if __name__ == "__main__":
    unittest.main()
