"""Report helpers for the sample app."""


def render(title, rows):
    lines = [f"# {title}"]
    for row in rows:
        lines.append(f"- {row}")
    return "\n".join(lines)
