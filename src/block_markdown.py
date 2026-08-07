from enum import Enum

from htmlnode import LeafNode, ParentNode
from inline_markdown import text_to_textnodes
from textnode import TextNode, TextType, text_node_to_html_node


class BlockType(Enum):
    PARAGRAPH = "paragraph"
    HEADING = "heading"
    CODE = "code"
    QUOTE = "quote"
    UNORDERED_LIST = "unordered_list"
    ORDERED_LIST = "ordered_list"


def markdown_to_blocks(markdown: str) -> list[str]:
    return [
        block.strip()
        for block in markdown.split("\n\n")
        if block.strip()
    ]


def block_to_block_type(block: str) -> BlockType:
    if block.startswith("#"):
        heading_parts = block.split(" ", 1)

        if (
            len(heading_parts) == 2
            and 1 <= len(heading_parts[0]) <= 6
            and heading_parts[0] == "#" * len(heading_parts[0])
        ):
            return BlockType.HEADING

    if block.startswith("```\n") and block.endswith("```"):
        return BlockType.CODE

    lines = block.split("\n")

    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST

    if all(
        line.startswith(f"{index}. ")
        for index, line in enumerate(lines, start=1)
    ):
        return BlockType.ORDERED_LIST

    return BlockType.PARAGRAPH


def text_to_children(text: str) -> list[LeafNode]:
    text_nodes = text_to_textnodes(text)

    return [
        text_node_to_html_node(text_node)
        for text_node in text_nodes
    ]


def markdown_to_html_node(markdown: str) -> ParentNode:
    blocks = markdown_to_blocks(markdown)
    children = []

    for block in blocks:
        block_type = block_to_block_type(block)

        if block_type == BlockType.PARAGRAPH:
            children.append(paragraph_to_html_node(block))

        elif block_type == BlockType.HEADING:
            children.append(heading_to_html_node(block))

        elif block_type == BlockType.CODE:
            children.append(code_to_html_node(block))

        elif block_type == BlockType.QUOTE:
            children.append(quote_to_html_node(block))

        elif block_type == BlockType.UNORDERED_LIST:
            children.append(unordered_list_to_html_node(block))

        elif block_type == BlockType.ORDERED_LIST:
            children.append(ordered_list_to_html_node(block))

    return ParentNode("div", children)


def paragraph_to_html_node(block: str) -> ParentNode:
    text = " ".join(block.split("\n"))
    return ParentNode("p", text_to_children(text))


def heading_to_html_node(block: str) -> ParentNode:
    heading_level = 0

    for character in block:
        if character != "#":
            break
        heading_level += 1

    text = block[heading_level + 1:]

    return ParentNode(
        f"h{heading_level}",
        text_to_children(text),
    )


def code_to_html_node(block: str) -> ParentNode:
    # Remove the opening ``` plus newline and the closing ```.
    code_text = block[4:-3]

    code_text_node = TextNode(code_text, TextType.TEXT)
    code_leaf = text_node_to_html_node(code_text_node)
    code_leaf.tag = "code"

    return ParentNode("pre", [code_leaf])


def quote_to_html_node(block: str) -> ParentNode:
    lines = block.split("\n")
    quote_lines = []

    for line in lines:
        quote_lines.append(line[1:].lstrip())

    text = " ".join(quote_lines)

    return ParentNode(
        "blockquote",
        text_to_children(text),
    )


def unordered_list_to_html_node(block: str) -> ParentNode:
    list_items = []

    for line in block.split("\n"):
        item_text = line[2:]
        list_items.append(
            ParentNode("li", text_to_children(item_text))
        )

    return ParentNode("ul", list_items)


def ordered_list_to_html_node(block: str) -> ParentNode:
    list_items = []

    for line in block.split("\n"):
        item_text = line.split(". ", 1)[1]
        list_items.append(
            ParentNode("li", text_to_children(item_text))
        )

    return ParentNode("ol", list_items)
