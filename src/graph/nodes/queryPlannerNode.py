from src.graph.prompt.queryPlannerPrompt import (
    get_system_prompt,
    get_user_prompt,
    QueryAnalysis,
)
from langchain_core.messages import AnyMessage, AIMessage



def createQueryPlannerNode(llmClient):

    async def query_planner_node(state):

        try:
            system_prompt = get_system_prompt()
            user_prompt = get_user_prompt(
                state["messages"][-1].content
            )

            result = await llmClient.generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                schema=QueryAnalysis,
            )
            print(result)

            if not result["success"]:
                return {
                    **state,
                    "isMultiStep": False,
                    "error": result["error"],
                }

            data: QueryAnalysis = result["data"]
            

            if (
                data.requires_decomposition
                and data.sub_questions
                and len(data.sub_questions) > 0
            ):
                sub_questions_formatted = "".join(
                    f"\n   {i + 1}. {question}"
                    for i, question in enumerate(data.sub_questions)
                )

                print(
                    f"Complex query - {len(data.sub_questions)} steps:"
                    f"{sub_questions_formatted}"
                )

                return {
                    **state,
                    "isMultiStep": True,
                    "subQuestions": data.sub_questions,
                    "currentStep": 0,
                    "subQueries": [],
                    "subResults": [],
                    "messages": [AIMessage(content=str(data))]
                }

            return {
                **state,
                "isMultiStep": False,
                "messages": [AIMessage(content=str(data))]
            }

        except Exception as error:
            print(f"Error analyzing query: {str(error)}")

            return {
                **state,
                "isMultiStep": False,
                "error": str(error),
            }

    return query_planner_node