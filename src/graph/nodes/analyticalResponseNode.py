from langchain_core.messages import AIMessage

from src.graph.prompt.analyticalResponsePrompt import (
    AnalyticalResponseSchema,
    get_system_prompt,
    get_user_prompt,
    get_error_prompt,
    get_no_results_prompt,
    get_multistep_prompt,
)


def createGenerateResponseNode(llm_client):

    async def generate_response_node(state):

        try:
            system_prompt = get_system_prompt()
            question = state["messages"][-1].content

            if state.get("error"):

                user_prompt = get_error_prompt(
                    question=question,
                    error=state["error"],
                )

            elif not state.get("dbResults"):

                user_prompt = get_no_results_prompt(
                    question=question,
                )

            elif (
                state.get("isMultiStep")
                and state.get("subResults")
                and state.get("subQuestions")
                and state.get("subQueries")
            ):

                steps = [
                    {
                        "step_number": i + 1,
                        "question": state["subQuestions"][i],
                        "query": state["subQueries"][i],
                        "results": state["subResults"][i],
                    }
                    for i in range(len(state["subResults"]))
                ]

                user_prompt = get_multistep_prompt(
                    question=question,
                    steps=steps,
                )

            else:

                user_prompt = get_user_prompt(
                    question=question,
                    query=state["query"],
                    db_results=state["dbResults"],
                )

            result = await llm_client.generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                schema=AnalyticalResponseSchema,
            )

            if not result["success"]:
                return {
                    "error": result["error"],
                    "messages": [
                        AIMessage(content=f"Erro ao gerar resposta: {result['error']}")
                    ],
                }

            data = result["data"]

            return {
                "messages": [
                    AIMessage(content=data.answer)
                ],
                "answer": data.answer,
                "followUpQuestions": data.follow_up_questions,
            }

        except Exception as error:

            return {
                "error": str(error),
                "messages": [
                    AIMessage(content=f"Erro ao gerar resposta: {str(error)}")
                ],
            }

    return generate_response_node