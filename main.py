import asyncio
from google.adk.runners import InMemoryRunner
from app_orchestrator import orchestrator_agent


# Create a single global event loop (good for Streamlit)
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)


def extract_final_text(events):
    """
    Pick the best human-readable text from the list of events.
    Works for both normal text and function_response results.
    """
    final_answer = None

    for event in events:
        content = getattr(event, "content", None)
        if not content:
            continue

        parts = getattr(content, "parts", None)
        if not parts:
            continue

        for part in parts:
            # 1) Prefer normal text parts
            text = getattr(part, "text", None)
            if text:
                t = text.strip()
                # ignore very tiny / boilerplate things
                if len(t) > 20 and not t.lower().startswith("for context:"):
                    final_answer = t

            # 2) Fallback to function_response.result
            fr = getattr(part, "function_response", None)
            if fr:
                result = fr.response.get("result")
                if isinstance(result, str) and len(result) > 20:
                    final_answer = result

    return final_answer or "⚠ No readable text found."


async def ai_process_input_async(user_input: str):
    """
    Async: run a *fresh* runner for each request (no sticky session).
    run_debug in this ADK version is an async function that returns
    an iterable (usually list) of events – NOT an async generator.
    """
    runner = InMemoryRunner(agent=orchestrator_agent,app_name="health_root")
    events = await runner.run_debug(user_input)  # <-- IMPORTANT: await, don't async-for

    # Make sure we always return something iterable
    try:
        return list(events)
    except TypeError:
        # If it's already a list-like object that can't be re-cast, just return as is
        return events


def ai_process_input(user_input: str) -> str:
    """
    Sync wrapper for Streamlit.
    """
    events = loop.run_until_complete(ai_process_input_async(user_input))
    return extract_final_text(events)
