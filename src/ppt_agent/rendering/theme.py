from dataclasses import dataclass, field
from typing import Dict


@dataclass(frozen=True)
class ColorPalette:
    """
    Defines all colors used by a presentation.
    """

    background: str
    surface: str
    primary: str
    secondary: str
    accent: str
    text: str
    text_muted: str
    border: str
    success: str
    warning: str
    danger: str
    white: str = "#FFFFFF"
    black: str = "#000000"


@dataclass(frozen=True)
class Typography:
    """
    Defines the presentation typography system.
    """

    heading_font: str = "Aptos Display"
    body_font: str = "Aptos"

    title_size: int = 42
    subtitle_size: int = 24
    section_title_size: int = 32
    slide_title_size: int = 28
    body_size: int = 18
    small_size: int = 12
    caption_size: int = 10


@dataclass(frozen=True)
class Spacing:
    
    margin_x: float = 0.7
    margin_y: float = 0.5

    title_to_content: float = 0.35

    element_gap: float = 0.25
    small_gap: float = 0.12

    card_padding: float = 0.25

    section_gap: float = 0.5


@dataclass(frozen=True)
class ShapeStyle:
   

    corner_radius: float = 0.15
    border_width: float = 1.0

    card_shadow: bool = False


@dataclass(frozen=True)
class Theme:
    

    name: str

    colors: ColorPalette = field(
        default_factory=lambda: ColorPalette(
            background="#F7F8FA",
            surface="#FFFFFF",
            primary="#172033",
            secondary="#40506A",
            accent="#2563EB",
            text="#172033",
            text_muted="#718096",
            border="#E2E8F0",
            success="#16A34A",
            warning="#D97706",
            danger="#DC2626",
        )
    )

    typography: Typography = field(
        default_factory=Typography
    )

    spacing: Spacing = field(
        default_factory=Spacing
    )

    shapes: ShapeStyle = field(
        default_factory=ShapeStyle
    )




DEFAULT_THEME = Theme(
    name="default"
)


DARK_THEME = Theme(
    name="dark",

    colors=ColorPalette(
        background="#0F172A",
        surface="#1E293B",
        primary="#F8FAFC",
        secondary="#CBD5E1",
        accent="#38BDF8",
        text="#F8FAFC",
        text_muted="#94A3B8",
        border="#334155",
        success="#4ADE80",
        warning="#FBBF24",
        danger="#F87171",
    ),

    typography=Typography(
        heading_font="Aptos Display",
        body_font="Aptos",
    ),
)


ACADEMIC_THEME = Theme(
    name="academic",

    colors=ColorPalette(
        background="#FAFAF9",
        surface="#FFFFFF",
        primary="#1C1917",
        secondary="#44403C",
        accent="#7C3AED",
        text="#292524",
        text_muted="#78716C",
        border="#E7E5E4",
        success="#15803D",
        warning="#B45309",
        danger="#B91C1C",
    ),
)


BUSINESS_THEME = Theme(
    name="business",

    colors=ColorPalette(
        background="#F8FAFC",
        surface="#FFFFFF",
        primary="#0F172A",
        secondary="#334155",
        accent="#0F766E",
        text="#0F172A",
        text_muted="#64748B",
        border="#CBD5E1",
        success="#15803D",
        warning="#B45309",
        danger="#B91C1C",
    ),
)


TECH_THEME = Theme(
    name="technology",

    colors=ColorPalette(
        background="#020617",
        surface="#0F172A",
        primary="#F8FAFC",
        secondary="#CBD5E1",
        accent="#06B6D4",
        text="#F8FAFC",
        text_muted="#94A3B8",
        border="#1E293B",
        success="#22C55E",
        warning="#EAB308",
        danger="#EF4444",
    ),
)




THEMES: Dict[str, Theme] = {
    "default": DEFAULT_THEME,
    "dark": DARK_THEME,
    "academic": ACADEMIC_THEME,
    "business": BUSINESS_THEME,
    "technology": TECH_THEME,
}


def get_theme(name: str = "default") -> Theme:
    """
    Retrieve a theme by name.

    Falls back to the default theme if the requested theme
    does not exist.
    """

    if hasattr(name, "value"):
        name = name.value

    return THEMES.get(
        str(name).lower(),
        DEFAULT_THEME,
    )
