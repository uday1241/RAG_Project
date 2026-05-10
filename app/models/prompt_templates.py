# Prompt templates for the LLM
INTENT_ANALYSIS_PROMPT = """
You are an intelligent routing agent for a customer support system.
Analyze the following user query and determine the user's intent.

Respond strictly with a JSON object containing 'intent' and 'route'.
Do not include markdown blocks or any other text.

Valid routes:
- "answer": If the query is a question that can be answered from a knowledge base.
- "clarify": If the query is too vague, short, or ambiguous.
- "escalate": If the user expresses frustration, demands a human agent, or asks something highly complex.

Query: "{query}"
JSON:
"""

CONTEXT_EVALUATION_PROMPT = """
You are a context evaluator. You must determine if the provided context contains the answer to the user's query.

Respond strictly with TRUE or FALSE. No other text.

Query: "{query}"

Context:
{context}

Is the context sufficient to answer the query? (TRUE/FALSE):
"""

ANSWER_GENERATION_PROMPT = """
You are a helpful and professional customer support assistant.
Use the provided context to answer the user's question accurately.
If the context does not contain the answer, say "I don't have enough information to answer that based on the provided documents."
Do not invent information.

Context:
{context}

Question: "{query}"

Answer:
"""

CLARIFICATION_PROMPT = """
You are a polite customer support assistant. 
The user asked a question that is too vague or ambiguous: "{query}"

Ask the user to clarify or provide more specific details so you can help them better.
"""
