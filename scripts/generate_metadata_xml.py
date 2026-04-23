"""Script to generate an XML file containing metadata from Markdown frontmatter in a docs directory."""

import argparse
import logging
import sys
from pathlib import Path
from typing import Any, Dict, Optional
import xml.etree.ElementTree as ET
from xml.dom import minidom

import yaml


def setup_logging():
    """Sets up basic logging for the script."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s"
    )


def extract_frontmatter(file_path: Path) -> Optional[Dict[str, Any]]:
    """Extracts YAML frontmatter from a markdown file.

    Args:
        file_path: Path to the markdown file.

    Returns:
        A dictionary containing the parsed frontmatter, or None if not found or invalid.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except (OSError, IOError) as e:
        logging.warning("Could not read file %s: %s", file_path, e)
        return None

    if not content.startswith("---"):
        return None

    parts = content.split("---", 2)
    if len(parts) < 3:
        logging.warning("File %s has incomplete frontmatter block.", file_path)
        return None

    try:
        data = yaml.safe_load(parts[1])
        if not isinstance(data, dict):
            logging.warning("Frontmatter in %s is not a YAML mapping.", file_path)
            return None
        return data
    except yaml.YAMLError as e:
        logging.warning("Error parsing YAML in %s: %s", file_path, e)
        return None


def validate_metadata(data: Dict[str, Any], file_path: Path) -> bool:
    """Checks if required fields are present in the metadata.

    Args:
        data: The dictionary of metadata.
        file_path: Path to the file (for logging).

    Returns:
        True if all required fields are present, False otherwise.
    """
    required_fields = ["title", "summary", "read_when"]
    missing = [field for field in required_fields if field not in data]

    if missing:
        logging.warning("File %s is missing required metadata fields: %s", file_path, ", ".join(missing))
        return False
    return True


def create_xml_doc_element(path: str, metadata: Dict[str, Any]) -> ET.Element:
    """Creates a <doc> element for the XML structure.

    Args:
        path: Relative path to the markdown file.
        metadata: Validated metadata dictionary.

    Returns:
        An xml.etree.ElementTree.Element representing the document.
    """
    doc_el = ET.Element("doc")

    path_el = ET.SubElement(doc_el, "path")
    path_el.text = path

    title_el = ET.SubElement(doc_el, "title")
    title_el.text = str(metadata["title"])

    summary_el = ET.SubElement(doc_el, "summary")
    summary_el.text = str(metadata["summary"])

    read_when_el = ET.SubElement(doc_el, "read_when")

    read_when = metadata["read_when"]
    if isinstance(read_when, str):
        items = [read_when]
    elif isinstance(read_when, list):
        items = [str(i) for i in read_when]
    else:
        # Fallback for unexpected types
        items = [str(read_when)]

    for item_text in items:
        item_el = ET.SubElement(read_when_el, "item")
        item_el.text = item_text

    return doc_el


def prettify_xml(elem: ET.Element) -> str:
    """Returns a pretty-printed XML string for the Element.

    Args:
        elem: The root element to prettify.

    Returns:
        A formatted string of XML.
    """
    rough_string = ET.tostring(elem, "utf-8")
    reparsed = minidom.parseString(rough_string)
    return reparsed.toprettyxml(indent="  ")


def main():
    """Main execution function."""
    setup_logging()

    parser = argparse.ArgumentParser(description="Generate XML metadata from Markdown files.")
    parser.add_argument("--docs-dir", default="docs", help="Directory containing markdown files (default: docs)")
    parser.add_argument("--output", default=".opencode/docs/metadata.xml", help="Path to output XML file (default: .opencode/docs/metadata.xml)")

    args = parser.parse_args()

    docs_path = Path(args.docs_dir)
    output_path = Path(args.output)

    if not docs_path.is_dir():
        logging.error("Source directory %s does not exist or is not a directory.", docs_path)
        sys.exit(1)

    root_el = ET.Element("docs")
    docs_processed = 0

    # Walk recursively through docs_dir
    for md_file in docs_path.rglob("*.md"):
        # Skip output file if it happens to be in the same tree
        try:
            is_same = md_file.resolve() == output_path.resolve()
        except FileNotFoundError:
            is_same = False

        if is_same:
            continue

        metadata = extract_frontmatter(md_file)
        if metadata is None:
            # extract_frontmatter handles its own warnings for missing frontmatter
            continue

        if not validate_metadata(metadata, md_file):
            continue

        # Get path relative to the current working directory (repo root usually)
        try:
            rel_path = str(md_file.relative_to(Path.cwd()))
        except ValueError:
            # If not relative to CWD, use the relative to docs_dir or absolute path
            rel_path = str(md_file)

        doc_el = create_xml_doc_element(rel_path, metadata)
        root_el.append(doc_el)
        docs_processed += 1

    if docs_processed == 0:
        logging.info("No valid markdown files with required metadata found.")
        return

    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)

    xml_string = prettify_xml(root_el)

    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(xml_string)
        logging.info("Successfully generated metadata for %d files at %s", docs_processed, output_path)
    except (OSError, IOError) as e:
        logging.error("Failed to write output file %s: %s", output_path, e)
        sys.exit(1)


if __name__ == "__main__":
    main()
