import os
import logging

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.tools import Tool
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

from tools.calculator import Calculator, CalculatorInput

# logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Load environment variables ---
load_dotenv(override=True)

def main():
    # --- 1. Read the Groq API key ---
    groq_api_key = os.getenv("GROQ_API_KEY")
    if not groq_api_key:
        logger.error("The GROQ_API_KEY environment variable is not set. Please configure it in the .env file.")
        return

    # --- 2. Initialize the Groq LLM client via its OpenAI-compatible endpoint ---
    try:
        llm = ChatOpenAI(
            model=os.getenv("GROQ_MODEL_NAME", "openai/gpt-oss-20b"),
            temperature=0.7,
            api_key=groq_api_key,
            base_url=os.getenv("LLM_API_BASE", "https://api.groq.com/openai/v1")
        )
        logger.info(f"Groq LLM client '{llm.model_name}' initialized successfully.")
    except Exception as e:
        logger.error(f"Error while initializing the Groq LLM: {e}")
        return

    # --- 3. Define the tools and the messages to send to the LLM ---
    tools = [
        Tool(
            name="Calculator",
            func=Calculator,
            description=(
                "Useful for performing arithmetic operations and mathematical functions (e.g. sqrt, log, sin). "
                "Takes a FORMAL mathematical expression as a string, e.g. '2 + 2 * 3' or 'sqrt(144) + 5'. "
                "Do NOT use natural language to describe the operation."
            ),
            args_schema=CalculatorInput
        )
    ]
    logger.info(f"{len(tools)} tools defined and ready for the agent.")

    # --- 4. Load the system prompt (persona + business rules) ---
    try:
        with open("prompts/system_prompt.txt", "r", encoding="utf-8") as f:
            system_prompt = f.read().strip()
        logger.info("System prompt loaded from 'prompts/system_prompt.txt'.")
    except FileNotFoundError:
        logger.error("The file 'prompts/system_prompt.txt' was not found. Make sure it exists.")
        return
    except Exception as e:
        logger.error(f"Error while loading the prompt: {e}")
        return

    # --- 5. Create the ReAct agent (LangGraph) ---
    # create_agent returns a compiled LangGraph graph that implements
    # the ReAct loop: Reason → Act (tool call) → Observe → Reason...
    agent = create_agent(llm, tools, system_prompt=system_prompt)
    logger.info("LangGraph ReAct agent created with the LLM and the Calculator tool.")

    # --- 6. Run the agent on calculation-focused questions ---
    questions = [
        "What is the square root of 144 plus 5?",
        "Calculate 15 * (3 + 7) / 2.",
        "What is 789 - 123?",
        "What is the result of (100 / 4) + (20 * 3)?",
        "Divide 1 by zero.", # Tests the tool's error handling
        "Is the sky blue?" # Tests whether the agent tries to use the calculator
    ]

    print("\n--- Start of agent tests (Calculator only) ---")
    for i, q in enumerate(questions):
        print(f"\n--- Question {i+1}: {q} ---")
        try:
            result = agent.invoke({"messages": [HumanMessage(content=q)]})
            final_answer = result["messages"][-1].content
            print(f"Agent's final answer: {final_answer}")
        except Exception as e:
            logger.error(f"Error while running the agent on the question '{q}': {e}")
            print(f"The agent encountered an error: {e}")
        print("---------------------------------")

    print("\n--- End of agent tests ---")

if __name__ == "__main__":
    main()
