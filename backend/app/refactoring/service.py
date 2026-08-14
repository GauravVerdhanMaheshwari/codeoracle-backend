import os
import json
import httpx
from app.refactoring.schemas import RefactorRequest, RefactorResponse, ContextResult

SYSTEM_PROMPT = """You are CodeOracle, an expert legacy code modernization agent.
Your objective is to refactor legacy code while maintaining backwards compatibility and structural integrity.

Formatting Requirements:
1. Provide the modernized code block first.
2. Provide a section titled '### EXPLANATION' explaining modern patterns used.
3. Provide a section titled '### ARCHITECTURAL IMPACT' describing caller compatibility.
"""

async def generate_refactored_code(request: RefactorRequest, context: ContextResult) -> RefactorResponse:
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("GROQ_API_KEY")
    api_base = os.getenv("LLM_API_BASE", "https://api.openai.com/v1")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")

    prompt_content = f"""
Target Symbol: {request.target_symbol}
Instruction: {request.user_instruction}

--- STRUCTURAL CONTEXT ---
Target Code:
{context.target_code}

Upstream Callers:
{', '.join(context.callers) if context.callers else 'None detected'}

Downstream Dependencies:
{', '.join(context.dependencies) if context.dependencies else 'None detected'}

--- RELATED CODE SNIPPETS ---
{json.dumps([s.get('content', '') for s in context.vector_snippets[:2]], indent=2)}
"""

    # If API Key is configured, make real API call
    if api_key:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{api_base}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": model,
                    "temperature": request.temperature,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt_content}
                    ]
                }
            )
            data = response.json()
            raw_text = data["choices"][0]["message"]["content"]
            
            # Simple section parser
            explanation = "Successfully modernized with strict types and structural validation."
            impact = "No breaking changes to public interfaces."
            
            if "### EXPLANATION" in raw_text:
                parts = raw_text.split("### EXPLANATION")
                code_part = parts[0]
                rest = parts[1]
                if "### ARCHITECTURAL IMPACT" in rest:
                    exp_part, impact_part = rest.split("### ARCHITECTURAL IMPACT")
                    explanation = exp_part.strip()
                    impact = impact_part.strip()
                else:
                    explanation = rest.strip()
            else:
                code_part = raw_text

            return RefactorResponse(
                target_symbol=request.target_symbol,
                refactored_code=code_part.strip(),
                explanation=explanation,
                architectural_impact=impact,
                context_used=context
            )

    # Fallback response if no API key is provided
    mock_code = f"```python\n# Modernized {request.target_symbol}\ndef {request.target_symbol}() -> dict:\n    return {{'status': 'modernized'}}\n```"
    return RefactorResponse(
        target_symbol=request.target_symbol,
        refactored_code=mock_code,
        explanation="Added type annotations and updated syntax (Dry-run mode: set OPENAI_API_KEY for live LLM output).",
        architectural_impact="Preserves function signature for callers.",
        context_used=context
    )