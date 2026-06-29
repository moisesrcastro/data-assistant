async def execute_query(query: str, postgres_service):

    try:
        is_valid = postgres_service.validate_query(query)

        if not is_valid:
            return {
                "results": None,
                "error": "Query validation failed."
            }

        results = postgres_service.query(query)

        return {
            "results": results,
            "error": None
        }

    except Exception as error:
        return {
            "results": None,
            "error": str(error)
        }


def handle_multi_step_progression(state, results):

    sub_results = state.get("subResults", []).copy()
    sub_results.append(results)

    return {
        "dbResults": results,
        "subResults": sub_results,
        "currentStep": state.get("currentStep", 0) + 1,
        "needsCorrection": False,
    }


def createQueryExecutorNode(postgres_service):

    async def query_executor_node(state):

        try:

            response = await execute_query(
                state["query"],
                postgres_service
            )

            results = response["results"]
            error = response["error"]
            print(f'➡️ RESULTS QUERY EXECUTOR: {results}')
            # Query inválida
            if error is not None and results is None:

                attempts = state.get("correctionAttempts", 0)

                if attempts < 3:
                    return {
                        "validationError": error,
                        "needsCorrection": True,
                        "correctionAttempts": attempts + 1,
                        "originalQuery": state.get(
                            "originalQuery",
                            state["query"]
                        ),
                    }

                return {
                    "error": "Maximum correction attempts reached."
                }

            # Nenhum resultado encontrado
            if results == []:
                return {
                    "dbResults": [],
                    "needsCorrection": False,
                    "error": "No results found."
                }

            # Fluxo multi-step
            if (
                state.get("isMultiStep")
                and state.get("currentStep") is not None
            ):
                return handle_multi_step_progression(
                    state,
                    results
                )

            # Fluxo simples
            return {
                "dbResults": results,
                "needsCorrection": False,
            }

        except Exception as error:

            return {
                "error": str(error)
            }

    return query_executor_node