def routeAfterExecutor(state):

    if (
        state["needsCorrection"]
        and (
            not state["correctionAttemps"]
            or state["correctionAttemps"] < 1
        )
    ):
        return "query_correction"


    return "generate_response"