from textnode import TextNode, TextType
import re


def split_nodes_delimiter(
    old_nodes: list[TextNode],
    delimiter: str,
    text_type: TextType,
) -> list[TextNode]:
    new_nodes: list[TextNode] = []

    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue

        sections = old_node.text.split(delimiter)

        # A valid pair of delimiters produces an odd number of sections.
        if len(sections) % 2 == 0:
            raise ValueError(
                f"Invalid Markdown syntax: unmatched delimiter {delimiter!r}"
            )

        for index, section in enumerate(sections):
            if section == "":
                continue

            if index % 2 == 0:
                new_nodes.append(TextNode(section, TextType.TEXT))
            else:
                new_nodes.append(TextNode(section, text_type))

    return new_nodes


def extract_markdown_images(text: str) -> list[tuple[str, str]]:
    return re.findall(
        r"!\[([^\[\]]*)\]\(([^\(\)]*)\)",
        text,
    )


def extract_markdown_links(text: str) -> list[tuple[str, str]]:
    return re.findall(
        r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)",
        text,
    )


def split_nodes_image(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []

    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue

        original_text = old_node.text
        images = extract_markdown_images(original_text)

        if not images:
            new_nodes.append(old_node)
            continue

        for image_alt, image_url in images:
            image_markdown = f"![{image_alt}]({image_url})"
            sections = original_text.split(image_markdown, 1)

            if sections[0]:
                new_nodes.append(
                    TextNode(sections[0], TextType.TEXT)
                )

            new_nodes.append(
                TextNode(image_alt, TextType.IMAGE, image_url)
            )

            original_text = sections[1]

        if original_text:
            new_nodes.append(
                TextNode(original_text, TextType.TEXT)
            )

    return new_nodes


def split_nodes_link(old_nodes: list[TextNode]) -> list[TextNode]:
    new_nodes: list[TextNode] = []

    for old_node in old_nodes:
        if old_node.text_type != TextType.TEXT:
            new_nodes.append(old_node)
            continue

        original_text = old_node.text
        links = extract_markdown_links(original_text)

        if not links:
            new_nodes.append(old_node)
            continue

        for anchor_text, url in links:
            link_markdown = f"[{anchor_text}]({url})"
            sections = original_text.split(link_markdown, 1)

            if sections[0]:
                new_nodes.append(
                    TextNode(sections[0], TextType.TEXT)
                )

            new_nodes.append(
                TextNode(anchor_text, TextType.LINK, url)
            )

            original_text = sections[1]

        if original_text:
            new_nodes.append(
                TextNode(original_text, TextType.TEXT)
            )

    return new_nodes


def text_to_textnodes(text: str) -> list[TextNode]:
    nodes = [TextNode(text, TextType.TEXT)]

    nodes = split_nodes_image(nodes)
    nodes = split_nodes_link(nodes)
    nodes = split_nodes_delimiter(nodes, "**", TextType.BOLD)
    nodes = split_nodes_delimiter(nodes, "_", TextType.ITALIC)
    nodes = split_nodes_delimiter(nodes, "`", TextType.CODE)

    return nodes
