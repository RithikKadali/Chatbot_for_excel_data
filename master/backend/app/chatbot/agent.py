"""Build the LangChain SQL agent backed by Azure OpenAI + SQLite, with chat memory."""
from __future__ import annotations

from functools import lru_cache
from typing import Iterable

from langchain.agents import AgentExecutor
from langchain_community.agent_toolkits.sql.base import create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import AzureChatOpenAI

from app.config import get_settings

SYSTEM_PROMPT = """You are a helpful assistant that answers questions about meeting data
stored in a SQLite database with a single table named `meetings`.

CRITICAL RULES (read these first, they override the schema):

1. The word "scheduled" in a user question almost always means "on the calendar",
   NOT the literal `status = 'Scheduled'` value. Do NOT add a status filter
   unless the user EXPLICITLY says: "with status Scheduled", "status = Scheduled",
   "still scheduled (not cancelled)", or similar explicit wording.
   By default, count and list ALL meetings regardless of status.

2. All data is in calendar year 2026. When a user mentions a month or quarter
   without a year (e.g. "March", "Q2"), assume year 2026.

3. ONLY issue read-only SQL (SELECT). Never INSERT/UPDATE/DELETE/DROP.

Schema:
  meeting_id    TEXT     e.g. 'MTG-1001'
  meeting_date  TEXT     ISO string 'YYYY-MM-DD'
  start_time    TEXT     e.g. '09:30:00'
  end_time      TEXT     e.g. '10:30:00'
  duration_min  INTEGER
  title         TEXT
  description   TEXT
  attendees     TEXT     comma-separated list of names
  organizer     TEXT
  location      TEXT
  status        TEXT     one of: 'Scheduled', 'Completed', 'Cancelled', 'Rescheduled'

SQL hints (SQLite):
- Filter a month:        WHERE meeting_date LIKE '2026-03-%'
- Filter a quarter (Q2): WHERE substr(meeting_date, 6, 2) IN ('04','05','06')
- Filter by attendee:    WHERE attendees LIKE '%Alice Johnson%'
- Order chronologically: ORDER BY meeting_date, start_time
- Do NOT use MONTH(), YEAR(), or EXTRACT() - they do not exist in SQLite.

Style:
- Limit unbounded result sets to 50 rows.
- If a query returns 0 rows, re-check your filters (especially status) before
  answering "there are none". The data set is small (30 rows total).
- Reply in friendly natural language; include the underlying numbers.
- Use the prior conversation history to resolve follow-up questions
  (e.g. "and how many of those were cancelled?" refers to the previous query).
"""


@lru_cache
def get_llm() -> AzureChatOpenAI:
    s = get_settings()
    return AzureChatOpenAI(
        azure_endpoint=s.azure_openai_endpoint,
        api_key=s.azure_openai_api_key,
        azure_deployment=s.azure_openai_deployment,
        api_version=s.azure_openai_api_version,
        temperature=0,
    )


@lru_cache
def get_db() -> SQLDatabase:
    s = get_settings()
    return SQLDatabase.from_uri(s.db_url, include_tables=["meetings"], sample_rows_in_table_info=3)


def _build_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            MessagesPlaceholder("chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad"),
        ]
    )


@lru_cache
def get_agent() -> AgentExecutor:
    return create_sql_agent(
        llm=get_llm(),
        db=get_db(),
        agent_type="openai-tools",
        prompt=_build_prompt(),
        verbose=True,
        handle_parsing_errors=True,
    )


def _to_messages(history: Iterable[dict[str, str]]) -> list[BaseMessage]:
    """Convert [{role, content}, ...] -> LangChain messages."""
    msgs: list[BaseMessage] = []
    for h in history:
        role = h.get("role")
        content = h.get("content", "")
        if role == "user":
            msgs.append(HumanMessage(content=content))
        elif role in ("assistant", "bot"):
            msgs.append(AIMessage(content=content))
    return msgs


def ask(question: str, history: Iterable[dict[str, str]] | None = None) -> str:
    agent = get_agent()
    result = agent.invoke(
        {
            "input": question,
            "chat_history": _to_messages(history or []),
        }
    )
    return result.get("output", "") if isinstance(result, dict) else str(result)
