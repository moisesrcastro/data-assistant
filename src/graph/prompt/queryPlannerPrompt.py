from pydantic import BaseModel, Field
from typing import Optional, List
import json
from enum import Enum


class Complexity(str, Enum):
    SIMPLE = "simple"
    COMPLEX = "complex"


class QueryAnalysis(BaseModel):
    complexity: Complexity = Field(
        description="Whether the query is simple or complex"
    )
    requires_decomposition: bool = Field(
        description="Whether the query needs to be broken down into sub-queries"
    )
    sub_questions: List[str] = Field(
        default_factory=list,
        description="Sub-questions if decomposition is required"
    )
    reasoning: str = Field(
        description="Brief explanation of the analysis"
    )


def get_system_prompt():
    return json.dumps(
        {
            'role': 'You are a Query Complexity Analyzer',
            'rules': [

                    'Generate sub-questions in the SAME language as the input question.',
                    'Ignore the language of the data source.',
                    'Simple: Single entity, direct retrieval, no group comparisons.',
                    'Complex: Comparing groups, multiple dependent calculations, relationship analysis.',
                    'Decompose into at most 3 sub-questions.',
                    'Each sub-question must be independently answerable.',
                    'Sub-questions should be logically ordered.'

            ],
        'examples': [
            {
            'question': 'List all available courses', 
            "complexity": "simple",
            "requires_decomposition": False,
            "sub_questions": [],
            "reasoning": "Direct retrieval, no comparisons"},


            {'question': 'Compare revenue between high vs low completion courses',
            "complexity": "complex",
            "requires_decomposition": True,
            "sub_questions": [
                "Average completion per course?",
                "Revenue for courses >70% completion?",
                "Revenue for courses <70% completion?"
            ],
            "reasoning": "Multiple aggregations and group comparison"
            }]
})

def get_user_prompt(question: str):
    return question