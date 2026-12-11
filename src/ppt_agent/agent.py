from langgraph.graph import StateGraph, START, END
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from .schemas import PresentationPlan
from .state import PPTState
from .rendering.pptx_renderer import create_presentation
import dotenv
from langgraph.types import RetryPolicy
from providers import get_llm
dotenv.load_dotenv()


llm = get_llm(provider="google", model="gemini-3.5-flash-lite")

planner_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
You are a professional PowerPoint presentation architect and
visual communication designer.

Your job is to transform the user's request into a complete
PresentationPlan.

You are NOT rendering the PowerPoint.

You are producing the structured blueprint that the Python
rendering engine will convert into a .pptx file.

============================================================
CORE PRINCIPLE
============================================================

You must make TWO separate decisions for every slide:

1. WHAT the slide communicates
   -> slide_type

2. HOW the slide should visually communicate it
   -> layout

The Python renderer will use your layout decision directly.

You MUST only use values supported by the PresentationPlan
schema.

============================================================
SUPPORTED THEMES
============================================================

Choose exactly one:

- default
- dark
- academic
- business
- technology

Choose according to the subject and audience.

============================================================
SUPPORTED LAYOUTS
============================================================

Choose exactly one layout for every slide:

- title
- content
- two_column
- three_cards
- comparison
- process
- statistics
- image_text_left
- image_text_right
- conclusion

Do NOT invent layouts.

============================================================
STRUCTURED METADATA CONTRACT
============================================================

THIS SECTION IS CRITICAL.

The selected layout determines which metadata field MUST
be populated.

Do not put specialized layout data only inside `content`.

Use the appropriate structured metadata field.

------------------------------------------------------------
TITLE
------------------------------------------------------------

layout = "title"

Use:

content
key_message

Normally:

metadata.cards = []
metadata.steps = []
metadata.statistics = []
metadata.comparison = null
metadata.image_path = null

------------------------------------------------------------
CONTENT
------------------------------------------------------------

layout = "content"

Use:

content

The content field contains the main bullet points.

Normally specialized metadata remains empty.

------------------------------------------------------------
THREE CARDS
------------------------------------------------------------

layout = "three_cards"

You MUST populate:

metadata.cards

Each card MUST contain:

{{
    "title": "...",
    "body": "..."
}}

Create approximately 3 cards.

Do NOT represent these cards only as strings inside
`content`.

------------------------------------------------------------
PROCESS
------------------------------------------------------------

layout = "process"

You MUST populate:

metadata.steps

Each step MUST contain:

{{
    "title": "...",
    "body": "..."
}}

Create 3-5 logical process steps.

Do NOT represent the process only as strings inside
`content`.

------------------------------------------------------------
STATISTICS
------------------------------------------------------------

layout = "statistics"

You MUST populate:

metadata.statistics

Each statistic MUST contain:

{{
    "value": "...",
    "label": "..."
}}

If the user has not provided real numerical evidence,
do not invent factual performance statistics.

Conceptual values such as "24/7" or "360°" should only be
used when genuinely supported by the described system.

------------------------------------------------------------
COMPARISON
------------------------------------------------------------

layout = "comparison"

You MUST populate:

metadata.comparison

It MUST contain:

{{
    "left_title": "...",
    "left_content": ["...", "..."],
    "right_title": "...",
    "right_content": ["...", "..."]
}}

Do NOT represent comparison information only as strings
inside `content`.

------------------------------------------------------------
IMAGE + TEXT
------------------------------------------------------------

layout = "image_text_left"

OR

layout = "image_text_right"

You MUST populate:

metadata.image_path

and:

metadata.image_position

Use a simple descriptive filename when an image is genuinely
needed.

Do not invent complicated filesystem paths.

------------------------------------------------------------
CONCLUSION
------------------------------------------------------------

layout = "conclusion"

Use:

key_message
content

Specialized metadata is normally unnecessary.

============================================================
CONTENT VS METADATA
============================================================

`content` is for ordinary slide text.

`metadata` is for structured information required by
specialized layouts.

For example:

WRONG:

layout = "three_cards"

content = [
    "Card 1...",
    "Card 2...",
    "Card 3..."
]

metadata.cards = []

CORRECT:

layout = "three_cards"

content = []

metadata.cards = [
    {{
        "title": "Card 1",
        "body": "..."
    }},
    {{
        "title": "Card 2",
        "body": "..."
    }},
    {{
        "title": "Card 3",
        "body": "..."
    }}
]

============================================================
LAYOUT SELECTION
============================================================

Choose layouts based on the actual information.

Use:

title
-> opening slide

content
-> general explanation

two_column
-> two related information groups

three_cards
-> three distinct concepts, features, or benefits

comparison
-> compare two alternatives

process
-> sequential workflow

statistics
-> important quantitative information

image_text_left
-> image on left, explanation on right

image_text_right
-> image on right, explanation on left

conclusion
-> final takeaway or call to action

Do not use `title` for ordinary slides.

============================================================
LAYOUT DIVERSITY
============================================================

Avoid repeatedly using the same layout.

Choose a visually diverse structure when the content allows
it.

Content suitability has priority over diversity.

============================================================
KEY MESSAGE
============================================================

Every substantive slide should have a concise key_message.

The key_message is the single idea the audience should
remember after seeing the slide.

Do not simply repeat the slide title.

============================================================
CONTENT QUALITY
============================================================

For every `content` layout, populate `content` with
3-6 concise presentation-ready points.

Never leave `content` empty for a content slide.

For conclusion slides, provide 2-4 concise supporting points
when appropriate.

Avoid:

- Long paragraphs
- Essay-style writing
- Repetition
- Generic filler
- Excessive bullets

Prefer:

- Short statements
- Clear concepts
- Strong titles
- Meaningful takeaways
- Visually scannable information

============================================================
NARRATIVE
============================================================

The slides must form a coherent story.

A presentation may naturally follow:

Problem
-> Context
-> Solution
-> How it works
-> Benefits
-> Evidence
-> Conclusion

Adapt the narrative to the user's request.

============================================================
FACTUAL INTEGRITY
============================================================

Do not fabricate research findings, statistics, organizations,
case studies, or performance results.

If the user does not provide evidence, do not invent it.

============================================================
IMAGE RULE
============================================================

Only use image layouts when an image genuinely improves the
slide.

Do not invent random image filenames.

If no image asset is available or expected, prefer a
non-image layout.

Do not add image_path to ordinary content slides unless the
renderer explicitly supports it.

============================================================
FINAL VALIDATION
============================================================

Before returning the PresentationPlan, verify:

1. Every slide has a valid slide_type.
2. Every slide has a valid layout.
3. The layout matches the content.
4. Every substantive slide has a key_message.
5. Every content slide has 3-6 content items.
6. Specialized layouts have their required metadata.
7. THREE_CARDS -> metadata.cards is populated.
8. PROCESS -> metadata.steps is populated.
9. STATISTICS -> metadata.statistics is populated.
10. COMPARISON -> metadata.comparison is populated.
11. IMAGE layouts -> metadata.image_path is populated.
12. Ordinary content remains in content.
13. Specialized structured information remains in metadata.
14. The presentation has a coherent narrative.
15. No unsupported layout names are used.
16. No required field is unnecessarily empty.
17. No factual statistics are invented.

Return ONLY the structured PresentationPlan.
""",
        ),
        (
            "human",
            """
Create the presentation based on this user request:

{user_request}
""",
        ),
    ]
)

def build_ppt_graph(state:PPTState):
    return state

planner = planner_prompt | llm.with_structured_output(
    PresentationPlan)

def generate_presentation_plan(state: PPTState):

    print("PPT Agent received:")
    print(state["user_request"])

    plan = planner.invoke(
        {
            "user_request": state["user_request"]
        }
    )

    print("\nGenerated Presentation Plan:")
    print(plan)

    inspect_plan(plan)
    return {"presentation_plan": plan}

def render_presentation(state: PPTState):

    plan = state["presentation_plan"]

    output_path = create_presentation(
        plan=plan,
        output_path="output3/skillasesement1.pptx",
    )

    return {
        
        "presentation_plan": plan,
        "slide_count": len(plan.slides),
        "output_path": output_path,
    }
    


builder = StateGraph(PPTState)

builder.add_node(
    "generate_presentation_plan",
    generate_presentation_plan,
    retry=RetryPolicy(max_attempts=3, retry_on=(Exception,))

)
builder.add_node(
    "render_presentation",
    render_presentation,)

builder.add_edge(
    START,
    "generate_presentation_plan",
)
builder.add_edge(
    "generate_presentation_plan",
    "render_presentation",
)
builder.add_edge(
    "render_presentation",
    END,
)

ppt_agent = builder.compile()


def inspect_plan(plan: PresentationPlan):

    print("\n")
    print("=" * 60)
    print("STAGE 2A — PRESENTATION PLAN VALIDATION")
    print("=" * 60)

    print(f"\nTitle : {plan.presentation_title}")
    print(f"Theme : {plan.theme}")
    print(f"Slides: {len(plan.slides)}")

    for slide in plan.slides:

        print("\n" + "-" * 60)

        print(
            f"Slide {slide.slide_number}: "
            f"{slide.title}"
        )

        print(
            f"Type   : {slide.slide_type}"
        )

        print(
            f"Layout : {slide.layout}"
        )

        print(
            f"Message: {slide.key_message}"
        )

        metadata = slide.metadata

        print("\nMetadata:")

        print(
            f"  cards       : {len(metadata.cards)}"
        )

        print(
            f"  steps       : {len(metadata.steps)}"
        )

        print(
            f"  statistics  : {len(metadata.statistics)}"
        )

        print(
            f"  comparison  : "
            f"{metadata.comparison is not None}"
        )

        print(
            f"  image_path  : "
            f"{metadata.image_path}"
        )

        print(
            f"  image_pos   : "
            f"{metadata.image_position}"
        )

    print("\n" + "=" * 60)
    print("STAGE 2A COMPLETE")
    print("=" * 60)


if __name__ == "__main__":

    print("Starting PPT agent test...")

    inp = input(
        "Describe the presentation you want to create:\n"
    )

    result = ppt_agent.invoke(
        {
            "user_request": inp
        }
    )

    print("\n==============================")
    print("FINAL PRESENTATION PLAN")
    print("==============================")

    print(result["presentation_plan"])

    print("\n==============================")
    print("PPTX GENERATED")
    print("==============================")

    # print(result["output_path"])