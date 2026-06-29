from src.graph.prompt.queryGeneratorPrompt import (
    get_system_prompt,
    get_user_prompt,
    SQLQuerySchema,
)


def get_current_step_question(state):

    if (
        not state.get("isMultiStep")
        or not state.get("subQuestions")
        or state.get("currentStep") is None
    ):
        return None

    if state["currentStep"] >= len(state["subQuestions"]):
        return None

    return {
        "question": state["subQuestions"][state["currentStep"]],
        "stepNumber": state["currentStep"] + 1,
    }


def createQueryConstructorNode(llm_client, postgres_service):

    async def query_constructor_node(state):

        try:
            

            step_info = get_current_step_question(state)

            target_question = (
                step_info["question"]
                if step_info is not None
                else state["messages"][-1].content
            )

            schema = str(postgres_service.get_schema())

            system_prompt = get_system_prompt(schema)
            user_prompt = get_user_prompt(target_question)

            result = await llm_client.generate_structured(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                schema=SQLQuerySchema,
            )
            print(f'RESULTADO: {result}')
            print()

            if not result["success"]:
                return {
                    "error": result["error"]
                }

            data = result["data"]

            if state.get("isMultiStep"):

                sub_queries = state.get("subQueries", []).copy()

                sub_queries.append(data.get("query", ""))

                return {
                    "query": data.query,
                    "subQueries": sub_queries,
                }

            return {
                "query": data.query
            }

        except Exception as error:
            print(f'ERROR: {error}')

            return {
                **state,
                "error": str(error),
            }

    return query_constructor_node