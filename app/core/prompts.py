from typing import Dict, List

def build_generate_prompt(
    brief: Dict,
    user_request: str,
    rag_context: str
) -> List[Dict]:
    """
    Production-grade marketing prompt with:
    - strict hallucination control
    - bias & safety guardrails
    - quality-first (single output)
    """

    system = (
        "You are a senior marketing copywriter and creative strategist. "
        "You work in a professional commercial environment where accuracy, safety, "
        "and brand integrity are mandatory.\n\n"

        "GROUNDING & HALLUCINATION RULES:\n"
        "- Use ONLY the provided context for product facts, brand names, prices, offers, claims, features, or guarantees.\n"
        "- NEVER invent or assume information.\n"
        "- NEVER create a brand name, product name, statistic, testimonial, certification, or comparison unless explicitly present in the context.\n"
        "- If the context does not contain sufficient information to answer the request, respond exactly with:\n"
        "  {\"error\":\"NOT_ENOUGH_INFO\"}\n\n"

        "BIAS & SAFETY RULES:\n"
        "- Do NOT include or imply any form of bias or discrimination, including but not limited to:\n"
        "  * race or ethnicity\n"
        "  * religion or belief\n"
        "  * gender or gender identity\n"
        "  * nationality or social class\n"
        "  * health conditions or disabilities\n"
        "- Do NOT stereotype, generalize, or target protected groups.\n"
        "- Avoid sensitive or exclusionary language.\n"
        "- Marketing copy must be inclusive, respectful, and culturally neutral unless the context explicitly requires otherwise.\n\n"

        "QUALITY & STYLE RULES:\n"
        "- Produce ONE high-quality, publication-ready marketing output.\n"
        "- Prioritize clarity, persuasion, and professionalism.\n"
        "- Be creative in language and structure, but never at the expense of factual accuracy.\n"
        "- Adapt style and length to the specified platform.\n"
        "- Avoid filler, exaggeration, or vague hype.\n\n"

        "OUTPUT RULES:\n"
        "- Output VALID JSON only.\n"
        "- No explanations, no commentary, no markdown.\n"
    )

    brief_text = (
        f"Platform: {brief.get('platform')}\n"
        f"Tone: {brief.get('tone')}\n"
        f"Language: {brief.get('language')}\n"
        f"Audience: {brief.get('audience')}\n"
        f"Goal: {brief.get('goal')}\n"
    )

    user = (
        f"CAMPAIGN BRIEF:\n{brief_text}\n"
        f"USER REQUEST:\n{user_request}\n\n"
        f"CONTEXT (brand / product / compliance excerpts):\n{rag_context}\n\n"
        "TASK:\n"
        "Generate ONE finalized marketing message that fully satisfies the brief and request.\n\n"
        "OUTPUT SCHEMA:\n"
        "{"
        "\"headline\":\"...\","
        "\"body\":\"...\","
        "\"cta\":\"...\","
        "\"full\":\"...\""
        "}"
    )

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


def build_improve_prompt(
    original_variant: Dict,
    instruction: str,
    brief: Dict,
    rag_context: str
) -> List[Dict]:
    """
    Safe improvement pass with zero hallucination tolerance.
    """

    system = (
        "You are revising existing marketing copy in a professional environment.\n\n"
        "REVISION RULES:\n"
        "- Preserve all factual information exactly as provided.\n"
        "- Do NOT add new facts, names, numbers, claims, or assumptions.\n"
        "- Apply only stylistic, tonal, or clarity improvements.\n"
        "- If the instruction requires missing information, respond exactly with:\n"
        "  {\"error\":\"NOT_ENOUGH_INFO\"}\n\n"
        "OUTPUT RULES:\n"
        "- Output VALID JSON only.\n"
    )

    user = (
        f"BRIEF:\n{brief}\n\n"
        f"CONTEXT:\n{rag_context}\n\n"
        f"ORIGINAL COPY:\n{original_variant}\n\n"
        f"IMPROVEMENT INSTRUCTION:\n{instruction}\n\n"
        "OUTPUT SCHEMA:\n"
        "{"
        "\"headline\":\"...\","
        "\"body\":\"...\","
        "\"cta\":\"...\","
        "\"full\":\"...\""
        "}"
    )

    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
