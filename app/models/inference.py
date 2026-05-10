import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from core.settings import config
from models.prompt_templates import INTENT_ANALYSIS_PROMPT, CONTEXT_EVALUATION_PROMPT, ANSWER_GENERATION_PROMPT, CLARIFICATION_PROMPT
from core.logging_config import setup_logger

logger = setup_logger(__name__)

class GroqInferenceClient:
    def __init__(self):
        logger.info(f"Initializing Inference Client: {config.MODEL_NAME}")
        self.inference_engine = ChatGroq(
            api_key=config.GROQ_API_KEY if config.GROQ_API_KEY else "dummy_key_to_prevent_crash_on_load", 
            model_name=config.MODEL_NAME, 
            temperature=0.0
        )

            
    def determine_intent(self, user_text: str) -> dict:
        formatted_prompt = INTENT_ANALYSIS_PROMPT.format(query=user_text)
        try:
            raw_response = self.inference_engine.invoke([HumanMessage(content=formatted_prompt)]).content
            start_pos = raw_response.find("{")
            end_pos = raw_response.rfind("}")
            if start_pos != -1 and end_pos != -1:
                return json.loads(raw_response[start_pos:end_pos+1])
            
            logger.error("JSON parsing failed for intent analysis.")
            return {"intent": "unknown", "route": "answer"}
        except Exception as err:
            logger.error(f"Inference error during routing: {err}")
            return {"intent": "unknown", "route": "answer"}

    def validate_context(self, user_text: str, context_block: str) -> bool:
        formatted_prompt = CONTEXT_EVALUATION_PROMPT.format(query=user_text, context=context_block)
        result = self.inference_engine.invoke([HumanMessage(content=formatted_prompt)]).content.strip().upper()
        if "YES" in result or "TRUE" in result:
            return True
        elif "NO" in result or "FALSE" in result:
            return False
        return True

    def produce_answer(self, user_text: str, context_block: str) -> str:
        formatted_prompt = ANSWER_GENERATION_PROMPT.format(query=user_text, context=context_block)
        return self.inference_engine.invoke([HumanMessage(content=formatted_prompt)]).content

    def request_clarification(self, user_text: str) -> str:
        formatted_prompt = CLARIFICATION_PROMPT.format(query=user_text)
        return self.inference_engine.invoke([HumanMessage(content=formatted_prompt)]).content
