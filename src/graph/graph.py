from typing import TypedDict, Annotated, List, Optional

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, AIMessage

from src.graph.nodes.conditionalNodes import routeAfterExecutor
from src.graph.nodes.queryPlannerNode import createQueryPlannerNode
from src.services.openRouter import OpenRouterService

from src.config import model_config

openrouter = OpenRouterService(model_config)


class QueryState(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]
    question: str
    query: str
    dbResults: list
    correctionAttempts: int
    validationError: str
    needsCorrection: bool
    isMultiStep: bool
    subQuestions: list
    currentStep: int
    subQueries: list
    subResults: list
    answer: str
    followUpQuestions: list
    error: str

async def mock_query_constructor(state):
    print("➡️ queryConstructor")
    return {
        "query": "SELECT * FROM table"
    }

async def mock_query_executor(state):
    print("➡️ queryExecutor")
    return {
        "needsCorrection": False
    }

async def mock_query_corrector(state):
    print("➡️ queryCorrector")
    return {}

async def mock_generate_response(state):
    print("➡️ generateResponse")
    return {
        "messages": [
            AIMessage(content=str(state))
        ]
    }

builder = StateGraph(QueryState)

builder.add_node('queryPlanner', createQueryPlannerNode(openrouter))
builder.add_node('queryConstructor',mock_query_constructor)
builder.add_node('queryExecutor',mock_query_executor)
builder.add_node('queryCorrector',mock_query_corrector)
builder.add_node('generateResponse',mock_generate_response)

builder.add_edge(START, 'queryPlanner')
builder.add_edge('queryPlanner', 'queryConstructor')
builder.add_edge('queryConstructor', 'queryExecutor')
builder.add_conditional_edges('queryExecutor', routeAfterExecutor, {'query_correction': 'queryCorrector',
                                                                   'generate_response': 'generateResponse'})
builder.add_edge('queryCorrector', 'queryExecutor')
builder.add_edge('generateResponse', END)

graph = builder.compile()

