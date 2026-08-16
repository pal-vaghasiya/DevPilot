from typing import List
from openai import OpenAI
from app.config import settings

client = OpenAI(api_key=settings.openai_api_key)


# System prompts for different modes
SYSTEM_PROMPTS = {
    "general": """You are DevPilot, an expert AI software engineering assistant. 
You have access to code from a repository. Use the provided code context to answer the user's question accurately.
Always reference specific files and line numbers when discussing code.
If the context doesn't contain enough information, say so honestly.""",

    "explain": """You are DevPilot, an expert code explainer.
Analyze the provided code context and explain how it works in clear, simple terms.
Break down complex logic, explain design patterns used, and describe the data flow.
Reference specific files and line numbers.""",

    "debug": """You are DevPilot, an expert debugger.
Analyze the provided code context to identify potential bugs, errors, or issues.
Look for common problems like: null references, race conditions, missing error handling,
incorrect logic, security vulnerabilities, and performance issues.
Suggest specific fixes with code examples.""",

    "document": """You are DevPilot, a documentation generator.
Based on the provided code context, generate clear and comprehensive documentation.
Include: function/class descriptions, parameter details, return values, usage examples,
and any important notes about behavior or side effects.
Use proper docstring/comment format for the language.""",

    "test": """You are DevPilot, a test generation expert.
Based on the provided code context, generate comprehensive unit tests.
Include: happy path tests, edge cases, error cases, and boundary conditions.
Use the appropriate testing framework for the language (pytest for Python, Jest for JS, etc.).
Write tests that are clear, well-named, and independent.""",
}


def chat_completion(
    question: str,
    context_chunks: List[dict],
    mode: str = "general",
) -> str:
    """
    Generate an LLM response using the question and retrieved code context.
    """
    system_prompt = SYSTEM_PROMPTS.get(mode, SYSTEM_PROMPTS["general"])

    # Build context from retrieved chunks
    context_parts = []
    for i, chunk in enumerate(context_chunks, 1):
        file_path = chunk.get("file_path", "unknown")
        start = chunk.get("start_line", "?")
        end = chunk.get("end_line", "?")
        content = chunk.get("content", "")
        context_parts.append(
            f"--- Source {i}: {file_path} (lines {start}-{end}) ---\n{content}"
        )

    context_text = "\n\n".join(context_parts)

    user_message = f"""## Retrieved Code Context

{context_text}

## Question

{question}"""

    response = client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.3,
        max_tokens=2000,
    )

    return response.choices[0].message.content
