from agents import (
    search_agent,
    reader_agent,
    writer_chain,
    reviser_chain,
    critic_chain,
)

import re
from typing import Callable, Optional


MAX_REVISIONS = 2
MIN_SCORE = 8


def extract_score(feedback: str) -> int:
    """Extract a critic score such as 'Score: 8/10'."""
    match = re.search(r"Score:\s*(\d+)\s*/\s*10", feedback)

    if match:
        return int(match.group(1))

    return 0


def run_research_pipeline(
    topic: str,
    progress_callback: Optional[Callable[[int, str, str], None]] = None,
) -> dict:
    """
    Run the research pipeline.

    progress_callback(percent, stage, message) is called whenever
    a real pipeline stage changes. This lets FastAPI stream the
    actual backend state to the browser.
    """

    def progress(percent: int, stage: str, message: str):
        if progress_callback:
            progress_callback(percent, stage, message)

    state = {}

    # ========================================================
    # STEP 1: SEARCH
    # ========================================================

    progress(
        5,
        "search",
        "Searching the web for reliable information..."
    )

    search_result = search_agent.invoke({
        "messages": [
            (
                "user",
                f"""Find recent, reliable and detailed information
about the following research topic:

{topic}

Use reliable sources and return useful titles, URLs and
information that can be used for deeper research."""
            )
        ]
    })

    state["search_results"] = search_result["messages"][-1].content

    progress(
        25,
        "search",
        "Web research completed. Relevant sources found."
    )

    # ========================================================
    # STEP 2: READER
    # ========================================================

    progress(
        28,
        "read",
        "Reading the most relevant source..."
    )

    reader_result = reader_agent.invoke({
        "messages": [
            (
                "user",
                f"""Based on the following search results about
'{topic}', identify the most relevant URL and scrape it
for deeper content.

Search Results:

{state['search_results']}
"""
            )
        ]
    })

    state["scraped_content"] = reader_result["messages"][-1].content

    progress(
        48,
        "read",
        "Source content extracted successfully."
    )

    # ========================================================
    # STEP 3: COMBINE RESEARCH
    # ========================================================

    research_combined = (
        f"SEARCH RESULTS:\n"
        f"{state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT:\n"
        f"{state['scraped_content']}"
    )

    state["research"] = research_combined

    # ========================================================
    # STEP 4: INITIAL REPORT
    # ========================================================

    progress(
        52,
        "write",
        "Writing and structuring the research report..."
    )

    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined,
    })

    progress(
        70,
        "write",
        "Initial research report generated."
    )

    # ========================================================
    # STEP 5: CRITIC + REVISION LOOP
    # ========================================================

    for revision_number in range(MAX_REVISIONS + 1):

        progress(
            73,
            "review",
            f"Reviewing report quality (attempt {revision_number + 1})..."
        )

        state["feedback"] = critic_chain.invoke({
            "report": state["report"]
        })

        score = extract_score(state["feedback"])

        state["score"] = score
        state["revisions"] = revision_number

        if score >= MIN_SCORE:
            progress(
                100,
                "complete",
                f"Research complete. Report accepted with score {score}/10."
            )
            break

        if revision_number >= MAX_REVISIONS:
            progress(
                100,
                "complete",
                "Maximum revisions reached. Returning the final report."
            )
            break

        next_revision = revision_number + 1
        progress(
            82,
            "revise",
            f"Critic score {score}/10. Revising the report ({next_revision}/{MAX_REVISIONS})..."
        )

        state["report"] = reviser_chain.invoke({
            "topic": topic,
            "research": research_combined,
            "report": state["report"],
            "feedback": state["feedback"],
        })

        progress(
            90,
            "revise",
            f"Revision {next_revision} completed. Sending it back for review..."
        )

    return state


if __name__ == "__main__":
    topic = input("\nEnter a research topic: ")

    result = run_research_pipeline(
        topic,
        progress_callback=lambda percent, stage, message:
            print(f"[{percent}%] {stage.upper()}: {message}")
    )

    print("\n" + "=" * 70)
    print("FINAL RESEARCH REPORT")
    print("=" * 70)
    print(result["report"])

    print("\n" + "=" * 70)
    print("CRITIC FEEDBACK")
    print("=" * 70)
    print(result["feedback"])

    print(f"\nFinal Score: {result['score']}/10")
    print(f"Revisions Used: {result['revisions']}")
