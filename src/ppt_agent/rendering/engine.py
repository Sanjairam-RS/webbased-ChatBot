from ..schemas import (LayoutType,SlidePlan,)

from . import layouts
from .theme import Theme





LAYOUT_REGISTRY = {
    LayoutType.TITLE: layouts.layout_title,
    LayoutType.CONTENT: layouts.layout_content,
    LayoutType.TWO_COLUMN: layouts.layout_two_column,
    LayoutType.THREE_CARDS: layouts.layout_three_cards,
    LayoutType.COMPARISON: layouts.layout_comparison,
    LayoutType.PROCESS: layouts.layout_process,
    LayoutType.STATISTICS: layouts.layout_statistics,
    LayoutType.IMAGE_TEXT_LEFT: layouts.layout_image_text,
    LayoutType.IMAGE_TEXT_RIGHT: layouts.layout_image_text,
    LayoutType.CONCLUSION: layouts.layout_conclusion,
}



def get_layout_renderer(layout: LayoutType):

    renderer = LAYOUT_REGISTRY.get(layout)

    if renderer is None:
        raise ValueError(
            f"Unsupported layout: {layout}"
        )

    return renderer




def render_slide( slide,slide_plan: SlidePlan,theme: Theme,):
    """
    Render one slide according to the layout
    selected by Qwen.

    IMPORTANT:
    This function does NOT choose the layout.

    Qwen -> SlidePlan.layout
                 ↓
            this function
                 ↓
            layout renderer
    """

    layout = slide_plan.layout

    renderer = get_layout_renderer(layout)

    metadata = slide_plan.metadata



    if layout == LayoutType.TITLE:

        return renderer(
            slide=slide,
            title=slide_plan.title,
            subtitle=slide_plan.key_message,
            theme=theme,
        )


    if layout == LayoutType.CONTENT:

        return renderer(
            slide=slide,
            title=slide_plan.title,
            content=slide_plan.content,
            key_message=slide_plan.key_message,
            theme=theme,
        )


    if layout == LayoutType.TWO_COLUMN:

        return renderer(
            slide=slide,
            title=slide_plan.title,
            left_title=(
                metadata.comparison.left_title
                if metadata.comparison
                else "Left"
            ),
            left_content=(
                metadata.comparison.left_content
                if metadata.comparison
                else []
            ),
            right_title=(
                metadata.comparison.right_title
                if metadata.comparison
                else "Right"
            ),
            right_content=(
                metadata.comparison.right_content
                if metadata.comparison
                else []
            ),
            theme=theme,
        )


    if layout == LayoutType.THREE_CARDS:

        return renderer(
            slide=slide,
            title=slide_plan.title,
            cards=[
                {
                    "title": card.title,
                    "body": card.body,
                }
                for card in metadata.cards
            ],
            theme=theme,
        )



    if layout == LayoutType.COMPARISON:

        if metadata.comparison is None:
            raise ValueError(
                "Comparison layout requires "
                "comparison metadata."
            )

        comparison = metadata.comparison

        return renderer(
            slide=slide,
            title=slide_plan.title,
            left_title=comparison.left_title,
            left_content=comparison.left_content,
            right_title=comparison.right_title,
            right_content=comparison.right_content,
            theme=theme,
        )



    if layout == LayoutType.PROCESS:

        return renderer(
            slide=slide,
            title=slide_plan.title,
            steps=[
                {
                    "title": step.title,
                    "body": step.body,
                }
                for step in metadata.steps
            ],
            theme=theme,
        )


    if layout == LayoutType.STATISTICS:

        return renderer(
            slide=slide,
            title=slide_plan.title,
            statistics=[
                {
                    "value": statistic.value,
                    "label": statistic.label,
                }
                for statistic in metadata.statistics
            ],
            theme=theme,
        )



    if layout in {
        LayoutType.IMAGE_TEXT_LEFT,
        LayoutType.IMAGE_TEXT_RIGHT,
    }:

        image_position = (
            "left"
            if layout == LayoutType.IMAGE_TEXT_LEFT
            else "right"
        )

        if not metadata.image_path:
            raise ValueError(
                "Image-text layout requires "
                "metadata.image_path."
            )

        return renderer(
            slide=slide,
            title=slide_plan.title,
            image_path=metadata.image_path,
            content=slide_plan.content,
            image_position=image_position,
            theme=theme,
        )


    if layout == LayoutType.CONCLUSION:

        return renderer(
            slide=slide,
            title=slide_plan.title,
            key_message=slide_plan.key_message or "",
            content=slide_plan.content,
            theme=theme,
        )


    raise ValueError(
        f"Layout '{layout}' has no rendering implementation."
    )