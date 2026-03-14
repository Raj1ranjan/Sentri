def build_style_block(preferences):
    if not preferences:
        return ""

    style_lines = []

    for p in preferences:
        text = p["content"].lower()

        if "short" in text or "concise" in text:
            style_lines.append("Keep responses concise.")

        if "step" in text:
            style_lines.append("Use step-by-step explanations when helpful.")

        if "technical" in text:
            style_lines.append("Maintain technical depth.")

        if "simple" in text:
            style_lines.append("Explain concepts in simple language.")

    if not style_lines:
        return ""

    style_block = "Response Style Guidelines:\n"
    for line in set(style_lines):
        style_block += f"- {line}\n"

    return style_block + "\n"