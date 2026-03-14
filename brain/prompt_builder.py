from brain.style_injector import build_style_block


def build_prompt(user_input, identity, memories, preferences):
    identity = identity or {}
    memories = memories or []
    preferences = preferences or []

    memory_block = ""

    # Identity Injection
    if isinstance(identity, dict) and identity.get("name"):
        name = identity["name"]
        memory_block += f"User's name is {name}.\n"
    else:
        name = None

    if isinstance(identity, dict) and identity.get("age"):
        memory_block += f"User is {identity['age']} years old.\n"

    # Relevant Memory Injection
    for m in memories:
        memory_block += f"- {m['content']}\n"

    # Soft Preference Style Injection
    style_block = build_style_block(preferences)

    system_prefix = (
        "You are Sentri, a personal AI assistant.\n\n"
        + style_block +
        "Long-term Memory Context:\n"
        + memory_block +
        "\nUse memory only when relevant.\n"
        "Do not invent or fabricate new memories.\n"
    )

    return system_prefix + "\nUser: " + user_input