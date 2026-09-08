from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field



class ThemeName(str, Enum):
   

    DEFAULT = "default"
    DARK = "dark"
    ACADEMIC = "academic"
    BUSINESS = "business"
    TECHNOLOGY = "technology"




class LayoutType(str, Enum):
    
    TITLE = "title"

    CONTENT = "content"

    TWO_COLUMN = "two_column"

    THREE_CARDS = "three_cards"

    COMPARISON = "comparison"

    PROCESS = "process"

    STATISTICS = "statistics"

    IMAGE_TEXT_LEFT = "image_text_left"

    IMAGE_TEXT_RIGHT = "image_text_right"

    CONCLUSION = "conclusion"



class SlideType(str, Enum):
    

    TITLE = "title"

    CONTENT = "content"

    COMPARISON = "comparison"

    PROCESS = "process"

    STATISTICS = "statistics"

    IMAGE_TEXT = "image_text"

    CONCLUSION = "conclusion"

    TWO_COLUMN = "two_column"

    THREE_CARDS = "three_cards"



class CardContent(BaseModel):
    

    title: str = Field(description="Short title of the card.")

    body: str = Field( description="Concise explanation of the card.")




class ProcessStep(BaseModel):
   

    title: str = Field(
        description="Short name of the process step."
    )

    body: str = Field(
        description="Concise explanation of the step."
    )




class Statistic(BaseModel):
    

    value: str = Field(
        description=(
            "The value to display, such as '87%', "
            "'10K+', '$2.4M', or '3.5x'."
                     ))

    label: str = Field(
        description=(
            "Short explanation of what the value represents."
                   ))



class ComparisonData(BaseModel):
    

    left_title: str = Field(
        description="Title of the left comparison side."
    )

    left_content: list[str] = Field(
        description="Points belonging to the left side."
    )

    right_title: str = Field(
        description="Title of the right comparison side."
    )

    right_content: list[str] = Field(
        description="Points belonging to the right side."
    )



class SlideMetadata(BaseModel):
    

    cards: list[CardContent] = Field(
        default_factory=list
    )

    steps: list[ProcessStep] = Field(
        default_factory=list
    )

    statistics: list[Statistic] = Field(
        default_factory=list
    )

    comparison: Optional[ComparisonData] = None

    image_path: Optional[str] = None

    image_position: Optional[str] = None



class SlidePlan(BaseModel):
    
    slide_number: int = Field(
        description="Sequential slide number starting from 1."
    )

    title: str = Field(
        description="Main title displayed on the slide."
    )

    slide_type: SlideType = Field(
        description=(
            "Semantic purpose of the slide."
        )
    )

    layout: LayoutType = Field(
        description=(
            "Visual layout selected by Qwen. "
            "Must be one of the supported LayoutType values."
        )
    )

    key_message: Optional[str] = Field(
        default=None,
        description=(
            "The single most important takeaway "
            "from this slide."
        )
    )

    content: list[str] = Field(
        default_factory=list,
        description=(
            "Main textual content or bullet points. "
            "Keep each item concise."
        )
    )

    metadata: SlideMetadata = Field(
        default_factory=SlideMetadata,
        description=(
            "Structured data needed by specialized layouts."
        )
    )




class PresentationPlan(BaseModel):
   

    presentation_title: str = Field(
        description=(
            "Title of the complete presentation."
        )
    )

    theme: ThemeName = Field(
        default=ThemeName.DEFAULT,
        description=(
            "Visual theme selected for the entire presentation."
        )
    )

    slides: list[SlidePlan] = Field(
        description=(
            "Ordered list of slides in the presentation."
        )
    )