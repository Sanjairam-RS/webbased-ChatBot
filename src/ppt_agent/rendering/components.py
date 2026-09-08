from typing import Iterable, Optional

from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

from .theme import Theme




def _hex_to_rgb(hex_color: str) -> RGBColor:
    """
    Convert '#RRGGBB' into python-pptx RGBColor.
    """

    hex_color = hex_color.lstrip("#")

    if len(hex_color) != 6:
        raise ValueError(
            f"Invalid hex color: {hex_color}"
        )

    return RGBColor(
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16),
    )


def _set_shape_fill(shape, color: str):
    """
    Apply a solid fill to a shape.
    """

    shape.fill.solid()
    shape.fill.fore_color.rgb = _hex_to_rgb(color)


def _set_shape_line(
    shape,
    color: str,
    width: float = 1.0,
):
    """
    Configure a shape's border.
    """

    shape.line.color.rgb = _hex_to_rgb(color)
    shape.line.width = Pt(width)



def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    theme: Theme,
    font_size: Optional[int] = None,
    bold: bool = False,
    color: Optional[str] = None,
    font_name: Optional[str] = None,
    alignment=PP_ALIGN.LEFT,
    vertical_alignment=MSO_ANCHOR.TOP,
):
    """
    Add a general-purpose text box.

    Coordinates and dimensions are expressed in inches.
    """

    textbox = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )

    text_frame = textbox.text_frame
    text_frame.clear()

    text_frame.word_wrap = True
    text_frame.vertical_anchor = vertical_alignment

    paragraph = text_frame.paragraphs[0]
    paragraph.alignment = alignment

    run = paragraph.add_run()
    run.text = text

    run.font.name = (
        font_name
        or theme.typography.body_font
    )

    run.font.size = Pt(
        font_size
        or theme.typography.body_size
    )

    run.font.bold = bold

    run.font.color.rgb = _hex_to_rgb(
        color
        or theme.colors.text
    )

    return textbox


def add_title(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    theme: Theme,
):
    """
    Add a presentation/slide title.
    """

    return add_text(
        slide=slide,
        text=text,
        x=x,
        y=y,
        width=width,
        height=height,
        theme=theme,
        font_size=theme.typography.slide_title_size,
        bold=True,
        color=theme.colors.primary,
        font_name=theme.typography.heading_font,
    )


def add_subtitle(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    theme: Theme,
):
    """
    Add a subtitle or supporting statement.
    """

    return add_text(
        slide=slide,
        text=text,
        x=x,
        y=y,
        width=width,
        height=height,
        theme=theme,
        font_size=theme.typography.subtitle_size,
        color=theme.colors.secondary,
    )



def add_bullet_list(
    slide,
    items: Iterable[str],
    x: float,
    y: float,
    width: float,
    height: float,
    theme: Theme,
    font_size: Optional[int] = None,
    bullet_gap: float = 0.16,
):
    """
    Add a vertically spaced bullet list.

    Each item becomes its own paragraph.
    """

    textbox = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )

    text_frame = textbox.text_frame
    text_frame.clear()
    text_frame.word_wrap = True

    items = list(items)

    for index, item in enumerate(items):

        paragraph = (
            text_frame.paragraphs[0]
            if index == 0
            else text_frame.add_paragraph()
        )

        paragraph.text = f"• {item}"

        paragraph.font.name = (
            theme.typography.body_font
        )

        paragraph.font.size = Pt(
            font_size
            or theme.typography.body_size
        )

        paragraph.font.color.rgb = _hex_to_rgb(
            theme.colors.text
        )

        paragraph.space_after = Pt(
            bullet_gap * 72
        )

    return textbox




def add_divider(
    slide,
    x: float,
    y: float,
    width: float,
    theme: Theme,
    color: Optional[str] = None,
    thickness: float = 1.0,
):
    """
    Add a horizontal divider line.
    """

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(thickness / 72),
    )

    _set_shape_fill(
        line,
        color or theme.colors.border,
    )

    line.line.fill.background()

    return line




def add_card(
    slide,
    x: float,
    y: float,
    width: float,
    height: float,
    theme: Theme,
    title: Optional[str] = None,
    body: Optional[str] = None,
    fill_color: Optional[str] = None,
    border_color: Optional[str] = None,
):
    """
    Add a reusable rounded card.

    Returns the created shape so layouts can further customize it.
    """

    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )

    _set_shape_fill(
        card,
        fill_color or theme.colors.surface,
    )

    _set_shape_line(
        card,
        border_color or theme.colors.border,
        theme.shapes.border_width,
    )

    padding = theme.spacing.card_padding

    if title:

        add_text(
            slide=slide,
            text=title,
            x=x + padding,
            y=y + padding,
            width=width - (padding * 2),
            height=0.45,
            theme=theme,
            font_size=theme.typography.section_title_size,
            bold=True,
            color=theme.colors.primary,
            font_name=theme.typography.heading_font,
        )

    if body:

        body_y = (
            y
            + padding
            + (0.55 if title else 0)
        )

        add_text(
            slide=slide,
            text=body,
            x=x + padding,
            y=body_y,
            width=width - (padding * 2),
            height=height - (body_y - y) - padding,
            theme=theme,
            font_size=theme.typography.body_size,
            color=theme.colors.text,
        )

    return card




def add_statistic(
    slide,
    value: str,
    label: str,
    x: float,
    y: float,
    width: float,
    height: float,
    theme: Theme,
    accent_color: Optional[str] = None,
):
    """
    Add a large-number statistic component.

    Example:

        87%
        Accuracy
    """

    accent = accent_color or theme.colors.accent

    add_text(
        slide=slide,
        text=value,
        x=x,
        y=y,
        width=width,
        height=0.75,
        theme=theme,
        font_size=38,
        bold=True,
        color=accent,
        font_name=theme.typography.heading_font,
    )

    add_text(
        slide=slide,
        text=label,
        x=x,
        y=y + 0.8,
        width=width,
        height=0.5,
        theme=theme,
        font_size=theme.typography.body_size,
        color=theme.colors.text_muted,
    )




def add_badge(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    theme: Theme,
    fill_color: Optional[str] = None,
    text_color: Optional[str] = None,
):
    """
    Add a small label/badge.
    """

    badge = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )

    _set_shape_fill(
        badge,
        fill_color or theme.colors.accent,
    )

    badge.line.fill.background()

    text_frame = badge.text_frame
    text_frame.clear()

    text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE

    paragraph = text_frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.CENTER

    run = paragraph.add_run()
    run.text = text

    run.font.name = theme.typography.body_font
    run.font.size = Pt(theme.typography.small_size)
    run.font.bold = True

    run.font.color.rgb = _hex_to_rgb(
        text_color or theme.colors.white
    )

    return badge



def add_image(
    slide,
    image_path: str,
    x: float,
    y: float,
    width: float,
    height: float,
):
    """
    Add an image to a fixed region.

    The layout engine decides the region.
    """

    picture = slide.shapes.add_picture(
        image_path,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )

    return picture



def add_footer(
    slide,
    text: str,
    theme: Theme,
    x: Optional[float] = None,
    y: float = 7.1,
    width: Optional[float] = None,
    height: float = 0.2,
):
    """
    Add a subtle footer.
    """

    x = (
        x
        if x is not None
        else theme.spacing.margin_x
    )

    width = (
        width
        if width is not None
        else 13.333 - (2 * theme.spacing.margin_x)
    )

    return add_text(
        slide=slide,
        text=text,
        x=x,
        y=y,
        width=width,
        height=height,
        theme=theme,
        font_size=theme.typography.caption_size,
        color=theme.colors.text_muted,
    )