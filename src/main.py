import os
import shutil
import sys

from block_markdown import markdown_to_html_node


def copy_directory(source: str, destination: str) -> None:
    os.makedirs(destination, exist_ok=True)

    for item in os.listdir(source):
        source_path = os.path.join(source, item)
        destination_path = os.path.join(destination, item)

        if os.path.isfile(source_path):
            print(f"Copying {source_path} -> {destination_path}")
            shutil.copy(source_path, destination_path)
        else:
            copy_directory(source_path, destination_path)


def extract_title(markdown: str) -> str:
    for line in markdown.split("\n"):
        if line.startswith("# "):
            return line[2:].strip()

    raise ValueError("Markdown document does not contain an h1 heading")


def generate_page(
    from_path: str,
    template_path: str,
    dest_path: str,
    basepath: str,
) -> None:
    print(
        f"Generating page from {from_path} "
        f"to {dest_path} using {template_path}"
    )

    with open(from_path, "r", encoding="utf-8") as markdown_file:
        markdown = markdown_file.read()

    with open(template_path, "r", encoding="utf-8") as template_file:
        template = template_file.read()

    content = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)

    page = template.replace("{{ Title }}", title)
    page = page.replace("{{ Content }}", content)

    page = page.replace('href="/', f'href="{basepath}')
    page = page.replace('src="/', f'src="{basepath}')

    destination_directory = os.path.dirname(dest_path)

    if destination_directory:
        os.makedirs(destination_directory, exist_ok=True)

    with open(dest_path, "w", encoding="utf-8") as output_file:
        output_file.write(page)


def generate_pages_recursive(
    dir_path_content: str,
    template_path: str,
    dest_dir_path: str,
    basepath: str,
) -> None:
    for entry in os.listdir(dir_path_content):
        source_path = os.path.join(dir_path_content, entry)
        destination_path = os.path.join(dest_dir_path, entry)

        if os.path.isfile(source_path):
            if source_path.endswith(".md"):
                destination_path = (
                    destination_path.removesuffix(".md") + ".html"
                )

                generate_page(
                    source_path,
                    template_path,
                    destination_path,
                    basepath,
                )
        else:
            generate_pages_recursive(
                source_path,
                template_path,
                destination_path,
                basepath,
            )


def main() -> None:
    basepath = "/"

    if len(sys.argv) > 1:
        basepath = sys.argv[1]

    static_dir = "static"
    output_dir = "docs"

    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)

    copy_directory(static_dir, output_dir)

    generate_pages_recursive(
        "content",
        "template.html",
        output_dir,
        basepath,
    )


if __name__ == "__main__":
    main()
