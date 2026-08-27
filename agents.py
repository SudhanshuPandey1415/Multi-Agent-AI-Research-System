from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import web_search, scrape_url

from dotenv import load_dotenv
from config import validate_required_environment

load_dotenv()
validate_required_environment()


# ============================================================
# LLM SETUP
# ============================================================

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_retries=2,
)


# ============================================================
# SEARCH AGENT
# ============================================================

def build_search_agent():

    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt="""You are a web research agent.

Your job is to find reliable and recent information
about the user's research topic.

Instructions:

1. Understand the research question carefully.
2. Use the web_search tool to search for relevant information.
3. Prefer authoritative and reliable sources.
4. Look for recent information when the topic requires it.
5. Return useful titles, URLs and snippets.
6. Avoid irrelevant or low-quality results.
7. Provide enough information for another research agent
   to select a source for deeper reading.

Do not invent URLs or facts."""
    )


# ============================================================
# READER AGENT
# ============================================================

def build_reader_agent():

    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt="""You are a research reading agent.

Your job is to examine search results provided by the
research system and identify the most relevant source
for the research topic.

You have access to a webpage scraping tool.

Instructions:

1. Carefully examine the search results.
2. Select the most relevant and reliable URL.
3. Use the scrape_url tool to read that webpage.
4. Extract useful factual information.
5. Ignore irrelevant navigation, advertisements,
   menus and unrelated content.
6. Return a concise but detailed summary of the
   useful information found.
7. Clearly mention the URL that was used.

Do not invent information that is not present
in the scraped content."""
    )


# ============================================================
# WRITER
# ============================================================

writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert research writer.

Your job is to create a clear, factual, structured and
professional research report using only the research
information provided to you.

Do not invent facts or sources."""
    ),

    (
        "human",
        """Write a detailed research report on the topic below.

Topic:
{topic}

Research Gathered:
{research}

Structure the report as:

# Introduction

Briefly introduce the topic and explain why it is important.

# Key Findings

Provide at least 3 well-explained findings.

# Conclusion

Summarize the most important insights.

# Sources

List all URLs found in the research.

Be factual, clear, professional and well-structured."""
    ),
])

writer_chain = writer_prompt | llm | StrOutputParser()


# ============================================================
# REVISER
# ============================================================

reviser_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are an expert research editor.

Your job is to improve a research report using the critic's
feedback.

Keep accurate information.
Do not invent facts.
Do not remove useful information unnecessarily.
Return ONLY the revised research report."""
    ),

    (
        "human",
        """Revise the following research report.

Topic:
{topic}

Original Research:
{research}

Current Report:
{report}

Critic Feedback:
{feedback}

Improve the report according to the feedback.

The final report must contain:

# Introduction

# Key Findings

# Conclusion

# Sources

Return ONLY the revised report."""
    ),
])

reviser_chain = reviser_prompt | llm | StrOutputParser()


# ============================================================
# CRITIC
# ============================================================

critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """You are a strict but constructive research critic.

Evaluate the research report for:

1. Accuracy
2. Relevance
3. Completeness
4. Clarity
5. Structure
6. Quality of explanation

Give a score from 1 to 10.

Use this exact format:

Score: X/10

Strengths:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""
    ),

    (
        "human",
        """Review the research report below.

Report:
{report}

Evaluate it strictly and provide specific,
actionable feedback."""
    ),
])

critic_chain = critic_prompt | llm | StrOutputParser()


# ============================================================
# INITIALIZE AGENTS ONCE
# ============================================================

search_agent = build_search_agent()
reader_agent = build_reader_agent()
