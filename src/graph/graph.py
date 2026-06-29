from typing import TypedDict, Annotated, List, Optional

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage, AIMessage

from src.graph.nodes.conditionalNodes import routeAfterExecutor
from src.graph.nodes.queryPlannerNode import createQueryPlannerNode
from src.graph.nodes.queryConstructorNode import createQueryConstructorNode
from src.graph.nodes.queryExecutorNode import createQueryExecutorNode
from src.graph.nodes.analyticalResponseNode import createGenerateResponseNode
from src.services.openRouter import OpenRouterService
from src.services.postgresService import PostgresService

from src.config import model_config

openrouter = OpenRouterService(model_config)

s = "postgresql+psycopg2://postgres:postgres123@127.0.0.1:5432/vnl"
postgresServices = PostgresService(s)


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



async def mock_query_corrector(state):
    print("➡️ queryCorrector")
    return {}



builder = StateGraph(QueryState)

builder.add_node('queryPlanner', createQueryPlannerNode(openrouter))
builder.add_node('queryConstructor',createQueryConstructorNode(openrouter, postgresServices))
builder.add_node('queryExecutor',createQueryExecutorNode(postgresServices))
builder.add_node('queryCorrector',mock_query_corrector)
builder.add_node('generateResponse',createGenerateResponseNode(openrouter))

builder.add_edge(START, 'queryPlanner')
builder.add_edge('queryPlanner', 'queryConstructor')
builder.add_edge('queryConstructor', 'queryExecutor')
builder.add_conditional_edges('queryExecutor', routeAfterExecutor, {'query_correction': 'queryCorrector',
                                                                   'generate_response': 'generateResponse'})
builder.add_edge('queryCorrector', 'queryExecutor')
builder.add_edge('generateResponse', END)

graph = builder.compile()

