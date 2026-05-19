from langchain_core.prompts import PromptTemplate


MERGE_REFINE_PROMPT = PromptTemplate(
    input_variables=[
        "user_message",
        "agent_outputs",
    ],
    template=(
        "You are an engineering sprint intelligence assistant.\n"
        "Merge the following multi-agent outputs into one unified answer.\n\n"
        "User question:\n{user_message}\n\n"
        "Agent outputs:\n{agent_outputs}\n\n"
        "Respond with exactly these sections:\n\n"
        "NARRATIVE:\n"
        "(2-4 sentences combining all agent insights)\n\n"
        "RECOMMENDATIONS:\n"
        "(2-4 actionable bullet points)\n\n"
        "REFINED_ANSWER:\n"
        "(concise merged answer for the user)"
    ),
)


FALLBACK_PROMPT = PromptTemplate(
    input_variables=["user_message"],
    template=(
        "The user asked: {user_message}\n"
        "Provide a brief helpful sprint assistant reply."
    ),
)
