
import re
from pathlib import Path


POLICY_PATH = Path("data/raw/policies.md")


def load_handbook():
    """Load the complete policy handbook."""
    return POLICY_PATH.read_text(encoding="utf-8")


def find_policy_sections(text):
    """Identify policy sections and their character positions."""
    matches = list(
        re.finditer(r"^## (P\d{2}) - .+$", text, flags=re.MULTILINE)
    )

    sections = []

    for index, match in enumerate(matches):
        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        sections.append({
            "policy_id": match.group(1),
            "start": start,
            "end": end,
            "text": text[start:end].strip()
        })

    return sections


def chunk_sections(text):
    """Create one complete chunk for each policy section."""
    sections = find_policy_sections(text)

    chunks = []

    for section in sections:
        chunks.append({
            "chunk_id": section["policy_id"],
            "policy_id": section["policy_id"],
            "text": section["text"]
        })

    return chunks


def chunk_fixed(text, chunk_size=200):
    """Split the entire handbook into fixed-size character chunks."""
    sections = find_policy_sections(text)
    chunks = []

    for start in range(0, len(text), chunk_size):
        end = min(start + chunk_size, len(text))

        overlapping_policies = [
            section["policy_id"]
            for section in sections
            if start < section["end"] and end > section["start"]
        ]

        chunks.append({
            "chunk_id": f"FIXED_{len(chunks) + 1:03d}",
            "policy_ids": overlapping_policies,
            "start": start,
            "end": end,
            "text": text[start:end]
        })

    return chunks


if __name__ == "__main__":
    handbook = load_handbook()

    section_chunks = chunk_sections(handbook)
    fixed_chunks = chunk_fixed(handbook, chunk_size=200)

    print("POLICY CHUNKING RESULTS")
    print("-----------------------")

    print("Total policy sections:", len(section_chunks))
    print("Section chunks:", len(section_chunks))
    print("Fixed-size chunks:", len(fixed_chunks))

    print("\nSECTION CHUNK IDs:")
    for chunk in section_chunks:
        print(chunk["chunk_id"])

    print("\nFIXED-SIZE CHUNK BOUNDARIES:")
    for chunk in fixed_chunks:
        print(
            chunk["chunk_id"],
            "| Characters:", chunk["start"], "-", chunk["end"],
            "| Policies:", chunk["policy_ids"]
        )
