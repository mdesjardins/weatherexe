"""
LED-style block numbers using ASCII 0xDB (█) character.
Numbers are designed to look like tall alarm clock digits.
"""

LED_DIGITS = {
    '0': [
        "█████",
        "█   █",
        "█   █",
        "█   █",
        "█   █",
        "█   █",
        "█████"
    ],
    '1': [
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █"
    ],
    '2': [
        "█████",
        "    █",
        "    █",
        "█████",
        "█    ",
        "█    ",
        "█████"
    ],
    '3': [
        "█████",
        "    █",
        "    █",
        "█████",
        "    █",
        "    █",
        "█████"
    ],
    '4': [
        "█   █",
        "█   █",
        "█   █",
        "█████",
        "    █",
        "    █",
        "    █"
    ],
    '5': [
        "█████",
        "█    ",
        "█    ",
        "█████",
        "    █",
        "    █",
        "█████"
    ],
    '6': [
        "█████",
        "█    ",
        "█    ",
        "█████",
        "█   █",
        "█   █",
        "█████"
    ],
    '7': [
        "█████",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █",
        "    █"
    ],
    '8': [
        "█████",
        "█   █",
        "█   █",
        "█████",
        "█   █",
        "█   █",
        "█████"
    ],
    '9': [
        "█████",
        "█   █",
        "█   █",
        "█████",
        "    █",
        "    █",
        "█████"
    ],
    ':': [
        "     ",
        "  █  ",
        "     ",
        "     ",
        "     ",
        "  █  ",
        "     "
    ],
    ' ': [
        "  ",
        "  ",
        "  ",
        "  ",
        "  ",
        "  ",
        "  "
    ],
    '-': [
        "     ",
        "     ",
        "     ",
        "█████",
        "     ",
        "     ",
        "     "
    ],
    '.': [
        "  ",
        "  ",
        "  ",
        "  ",
        "  ",
        "  ",
        "██"
    ],
    '°': [
        " █ ",
        "█ █",
        " █ ",
        "   ",
        "   ",
        "   ",
        "   "
    ],
    'F': [
        "█████",
        "█    ",
        "█    ",
        "████ ",
        "█    ",
        "█    ",
        "█    "
    ],
    'C': [
        "█████",
        "█    ",
        "█    ",
        "█    ",
        "█    ",
        "█    ",
        "█████"
    ]
}


def render_number(text):
    """
    Render a string of numbers/characters as LED-style block digits.

    Args:
        text: String containing digits, colons, spaces, hyphens, or periods

    Returns:
        String with LED-style rendering of the input text
    """
    lines = [""] * 7

    for char in str(text):
        if char not in LED_DIGITS:
            char = ' '

        digit_lines = LED_DIGITS[char]
        for i in range(7):
            lines[i] += digit_lines[i] + "  "

    return "\n".join(lines)


def append_units(rendered_text, unit='F'):
    """
    Append degree symbol and temperature unit to rendered LED numbers.

    Args:
        rendered_text: Output from render_number()
        unit: Temperature unit ('F' or 'C')

    Returns:
        String with degree symbol and unit appended
    """
    if not rendered_text:
        return ""

    unit = unit.upper()
    if unit not in ['F', 'C']:
        unit = 'F'

    # Get the LED representation of degree symbol and unit
    degree_unit = render_number(f"°{unit}")

    # Split both into lines
    text_lines = rendered_text.split('\n')
    unit_lines = degree_unit.split('\n')

    # Combine line by line
    result_lines = []
    for i in range(min(len(text_lines), len(unit_lines))):
        result_lines.append(text_lines[i] + unit_lines[i])

    return '\n'.join(result_lines)


def demo():
    """Demonstrate the LED numbers."""
    print("LED Numbers Demo:\n")

    print("All digits:")
    print(render_number("0123456789"))
    print("\n")

    print("Time display:")
    print(render_number("12:34:56"))
    print("\n")

    print("Temperature:")
    print(render_number("72.5"))
    print("\n")

    print("Temperature with unit:")
    print(append_units(render_number("72"), "F"))
    print("\n")

    print("Celsius temperature:")
    print(append_units(render_number("22"), "C"))
    print("\n")

    print("Negative number:")
    print(render_number("-45"))
    print("\n")


if __name__ == "__main__":
    demo()
