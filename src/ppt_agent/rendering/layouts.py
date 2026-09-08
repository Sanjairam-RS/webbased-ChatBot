from typing import Optional

from pptx import Presentation
from pptx.enum.text import PP_ALIGN

from .components import (
    add_badge,
    add_bullet_list,
    add_card,
    add_divider,
    add_image,
    add_statistic,
    add_subtitle,
    add_text,
    add_title,
)
from .theme import Theme




SLIDE_WIDTH = 13.333
SLIDE_HEIGHT = 7.5



def _content_width(theme: Theme) -> float:
    """
    Calculate usable horizontal slide space.
    """

    return (
        SLIDE_WIDTH
        - (2 * theme.spacing.margin_x)
    )


def _content_x(theme: Theme) -> float:
    """
    Return standard left margin.
    """

    return theme.spacing.margin_x


def _title_y(theme: Theme) -> float:
    """
    Standard title position.
    """

    return theme.spacing.margin_y


def _content_y(theme: Theme) -> float:
    """
    Standard content starting position.
    """

    return (
        theme.spacing.margin_y
        + 0.65
        + theme.spacing.title_to_content
    )



def layout_title(
    slide,
    title: str,
    subtitle: Optional[str],
    theme: Theme,
):
    """
    Large centered title slide.
    """

    add_text(
        slide=slide,
        text=title,
        x=1.0,
        y=2.3,
        width=11.3,
        height=1.2,
        theme=theme,
        font_size=theme.typography.title_size,
        bold=True,
        color=theme.colors.primary,
        font_name=theme.typography.heading_font,
        alignment=PP_ALIGN.CENTER,
    )

    if subtitle:

        add_text(
            slide=slide,
            text=subtitle,
            x=1.5,
            y=3.7,
            width=10.3,
            height=0.8,
            theme=theme,
            font_size=theme.typography.subtitle_size,
            color=theme.colors.secondary,
            alignment=PP_ALIGN.CENTER,
        )




def layout_content(
    slide,
    title: str,
    content: list[str],
    key_message: Optional[str],
    theme: Theme,
):
    """
    Standard title + message + bullet layout.
    """

    x = _content_x(theme)
    y = _title_y(theme)
    width = _content_width(theme)

    add_title(
        slide,
        title,
        x,
        y,
        width,
        0.65,
        theme,
    )

    content_start = _content_y(theme)

    if key_message:

        add_text(
            slide=slide,
            text=key_message,
            x=x,
            y=content_start,
            width=width,
            height=0.65,
            theme=theme,
            font_size=20,
            bold=True,
            color=theme.colors.accent,
        )

        content_start += 0.85

    add_bullet_list(
        slide=slide,
        items=content,
        x=x,
        y=content_start,
        width=width,
        height=4.5,
        theme=theme,
    )




def layout_two_column(
    slide,
    title: str,
    left_title: str,
    left_content: list[str],
    right_title: str,
    right_content: list[str],
    theme: Theme,
):
    """
    Two-column card layout.
    """

    x = _content_x(theme)
    y = _title_y(theme)

    width = _content_width(theme)

    add_title(
        slide,
        title,
        x,
        y,
        width,
        0.65,
        theme,
    )

    gap = theme.spacing.element_gap

    column_width = (
        (width - gap) / 2
    )

    card_y = _content_y(theme)
    card_height = 4.9

    add_card(
        slide=slide,
        x=x,
        y=card_y,
        width=column_width,
        height=card_height,
        theme=theme,
        title=left_title,
    )

    add_bullet_list(
        slide=slide,
        items=left_content,
        x=x + theme.spacing.card_padding,
        y=card_y + 1.0,
        width=column_width - (
            2 * theme.spacing.card_padding
        ),
        height=3.5,
        theme=theme,
    )

    right_x = x + column_width + gap

    add_card(
        slide=slide,
        x=right_x,
        y=card_y,
        width=column_width,
        height=card_height,
        theme=theme,
        title=right_title,
    )

    add_bullet_list(
        slide=slide,
        items=right_content,
        x=right_x + theme.spacing.card_padding,
        y=card_y + 1.0,
        width=column_width - (
            2 * theme.spacing.card_padding
        ),
        height=3.5,
        theme=theme,
    )



def layout_three_cards(
    slide,
    title: str,
    cards: list[dict],
    theme: Theme,
):
    """
    Three-card visual layout.

    Expected card format:

    {
        "title": "...",
        "body": "..."
    }
    """

    x = _content_x(theme)
    y = _title_y(theme)
    width = _content_width(theme)

    add_title(
        slide,
        title,
        x,
        y,
        width,
        0.65,
        theme,
    )

    gap = theme.spacing.element_gap

    card_width = (
        width - (2 * gap)
    ) / 3

    card_y = _content_y(theme)
    card_height = 4.8

    for index, card in enumerate(cards[:3]):

        card_x = (
            x
            + index * (card_width + gap)
        )

        add_card(
            slide=slide,
            x=card_x,
            y=card_y,
            width=card_width,
            height=card_height,
            theme=theme,
            title=card.get("title"),
            body=card.get("body"),
        )



def layout_comparison(
    slide,
    title: str,
    left_title: str,
    left_content: list[str],
    right_title: str,
    right_content: list[str],
    theme: Theme,
):
    """
    Comparison layout.

    Visually emphasizes two alternatives.
    """

    x = _content_x(theme)
    y = _title_y(theme)

    width = _content_width(theme)

    add_title(
        slide,
        title,
        x,
        y,
        width,
        0.65,
        theme,
    )

    gap = 0.35

    column_width = (
        width - gap
    ) / 2

    card_y = _content_y(theme)
    card_height = 4.8

    # Left side
    add_card(
        slide=slide,
        x=x,
        y=card_y,
        width=column_width,
        height=card_height,
        theme=theme,
        title=left_title,
    )

    add_bullet_list(
        slide=slide,
        items=left_content,
        x=x + 0.3,
        y=card_y + 1.0,
        width=column_width - 0.6,
        height=3.5,
        theme=theme,
    )

    # VS indicator
    vs_x = (
        x
        + column_width
        + (gap / 2)
        - 0.2
    )

    add_badge(
        slide=slide,
        text="VS",
        x=vs_x,
        y=card_y + 2.0,
        width=0.4,
        height=0.4,
        theme=theme,
    )

    # Right side
    right_x = x + column_width + gap

    add_card(
        slide=slide,
        x=right_x,
        y=card_y,
        width=column_width,
        height=card_height,
        theme=theme,
        title=right_title,
    )

    add_bullet_list(
        slide=slide,
        items=right_content,
        x=right_x + 0.3,
        y=card_y + 1.0,
        width=column_width - 0.6,
        height=3.5,
        theme=theme,
    )




def layout_process(
    slide,
    title: str,
    steps: list[dict],
    theme: Theme,
):
    """
    Horizontal process layout.

    Expected step format:

    {
        "title": "...",
        "body": "..."
    }
    """

    x = _content_x(theme)
    y = _title_y(theme)

    width = _content_width(theme)

    add_title(
        slide,
        title,
        x,
        y,
        width,
        0.65,
        theme,
    )

    steps = steps[:5]

    gap = 0.2

    step_width = (
        width
        - ((len(steps) - 1) * gap)
    ) / len(steps)

    step_y = _content_y(theme)

    for index, step in enumerate(steps):

        step_x = (
            x
            + index * (step_width + gap)
        )

        # Number
        add_badge(
            slide=slide,
            text=f"{index + 1:02d}",
            x=step_x,
            y=step_y,
            width=0.55,
            height=0.35,
            theme=theme,
        )

        # Step title
        add_text(
            slide=slide,
            text=step.get("title", ""),
            x=step_x,
            y=step_y + 0.55,
            width=step_width,
            height=0.6,
            theme=theme,
            font_size=18,
            bold=True,
            color=theme.colors.primary,
            font_name=theme.typography.heading_font,
        )

        # Step description
        add_text(
            slide=slide,
            text=step.get("body", ""),
            x=step_x,
            y=step_y + 1.2,
            width=step_width,
            height=2.0,
            theme=theme,
            font_size=14,
            color=theme.colors.text_muted,
        )

        # Connector
        if index < len(steps) - 1:

            connector_x = (
                step_x
                + step_width
                + 0.03
            )

            add_divider(
                slide=slide,
                x=connector_x,
                y=step_y + 0.18,
                width=gap - 0.06,
                theme=theme,
                color=theme.colors.accent,
                thickness=2,
            )



def layout_statistics(
    slide,
    title: str,
    statistics: list[dict],
    theme: Theme,
):
    """
    Large-number statistics dashboard.

    Expected format:

    {
        "value": "87%",
        "label": "Accuracy"
    }
    """

    x = _content_x(theme)
    y = _title_y(theme)
    width = _content_width(theme)

    add_title(
        slide,
        title,
        x,
        y,
        width,
        0.65,
        theme,
    )

    statistics = statistics[:4]

    gap = theme.spacing.element_gap

    stat_width = (
        width
        - ((len(statistics) - 1) * gap)
    ) / len(statistics)

    stat_y = _content_y(theme)

    for index, statistic in enumerate(statistics):

        stat_x = (
            x
            + index * (stat_width + gap)
        )

        add_card(
            slide=slide,
            x=stat_x,
            y=stat_y,
            width=stat_width,
            height=2.6,
            theme=theme,
        )

        add_statistic(
            slide=slide,
            value=str(
                statistic.get("value", "")
            ),
            label=statistic.get(
                "label",
                "",
            ),
            x=stat_x + 0.3,
            y=stat_y + 0.55,
            width=stat_width - 0.6,
            height=1.6,
            theme=theme,
        )



def layout_image_text(
    slide,
    title: str,
    image_path: str,
    content: list[str],
    image_position: str,
    theme: Theme,
):
    """
    Image + text layout.

    image_position:
        "left"
        "right"
    """

    x = _content_x(theme)
    y = _title_y(theme)

    width = _content_width(theme)

    add_title(
        slide,
        title,
        x,
        y,
        width,
        0.65,
        theme,
    )

    content_y = _content_y(theme)

    image_width = width * 0.48
    text_width = width * 0.42

    if image_position == "left":

        add_image(
            slide=slide,
            image_path=image_path,
            x=x,
            y=content_y,
            width=image_width,
            height=4.6,
        )

        add_bullet_list(
            slide=slide,
            items=content,
            x=x + image_width + 0.45,
            y=content_y + 0.2,
            width=text_width,
            height=4.2,
            theme=theme,
        )

    else:

        add_bullet_list(
            slide=slide,
            items=content,
            x=x,
            y=content_y + 0.2,
            width=text_width,
            height=4.2,
            theme=theme,
        )

        add_image(
            slide=slide,
            image_path=image_path,
            x=x + width - image_width,
            y=content_y,
            width=image_width,
            height=4.6,
        )




def layout_conclusion(
    slide,
    title: str,
    key_message: str,
    content: list[str],
    theme: Theme,
):
    """
    Strong closing slide.
    """

    x = _content_x(theme)
    width = _content_width(theme)

    add_text(
        slide=slide,
        text=title,
        x=x,
        y=1.4,
        width=width,
        height=0.8,
        theme=theme,
        font_size=theme.typography.title_size,
        bold=True,
        color=theme.colors.primary,
        font_name=theme.typography.heading_font,
        alignment=PP_ALIGN.CENTER,
    )

    add_text(
        slide=slide,
        text=key_message,
        x=1.5,
        y=2.6,
        width=10.3,
        height=1.0,
        theme=theme,
        font_size=26,
        bold=True,
        color=theme.colors.accent,
        alignment=PP_ALIGN.CENTER,
    )

    if content:

        add_bullet_list(
            slide=slide,
            items=content,
            x=2.0,
            y=4.0,
            width=9.3,
            height=2.0,
            theme=theme,
        )