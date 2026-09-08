from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

from ..schemas import PresentationPlan
from .engine import render_slide
from .theme import get_theme

from .components import _hex_to_rgb



SLIDE_WIDTH = 13.333
SLIDE_HEIGHT = 7.5


def create_presentation(plan: PresentationPlan,output_path: str = "output/presentation.pptx",):
    """
    Convert a PresentationPlan into a PowerPoint file.

    Qwen decides:
        - theme
        - slide order
        - slide type
        - layout
        - content
        - metadata

    This renderer decides:
        - how to construct the actual .pptx
        - which Python layout renderer to execute
    """

  

    prs = Presentation()

    prs.slide_width = Inches(SLIDE_WIDTH)
    prs.slide_height = Inches(SLIDE_HEIGHT)

    

    if len(prs.slides) > 0:

        first_slide = prs.slides[0]

        slide_id = first_slide.slide_id

        prs.part.drop_rel(
            first_slide.part.rId
        )

        prs.slides._sldIdLst.remove(
            next(
                slide_id_element
                for slide_id_element in prs.slides._sldIdLst
                if slide_id_element.id == slide_id
            )
        )


    theme_name = plan.theme.value

    theme = get_theme(theme_name)


    for slide_plan in plan.slides:

        slide = prs.slides.add_slide(prs.slide_layouts[6])

    

        background = slide.background

        fill = background.fill

        fill.solid()

        

        fill.fore_color.rgb = _hex_to_rgb(theme.colors.background)

      
        render_slide(
            slide=slide,
            slide_plan=slide_plan,
            theme=theme,
        )

 

    output = Path(output_path)

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )



    prs.save(output)

    print(
        f"\nPresentation successfully created:"
        f"\n{output.resolve()}"
    )

    return str(output)