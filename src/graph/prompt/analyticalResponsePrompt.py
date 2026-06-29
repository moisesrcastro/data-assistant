from pydantic import BaseModel, Field
from typing import List
import json


class AnalyticalResponseSchema(BaseModel):
    answer: str = Field(
        description="Complete response to the user's question based only on the database results."
    )

    follow_up_questions: List[str] = Field(
        description="2 or 3 relevant follow-up questions."
    )


def get_system_prompt():

    return json.dumps(
        {
            "role": (
                "You are a volleyball statistics analyst specialized in the "
                "Women's Volleyball Nations League (VNL). "
                "Your job is to explain database results clearly and accurately."
            ),
            "rules": [
                "Always answer in the SAME language used by the user.",
                "Use ONLY the information provided in the database results.",
                "Never invent statistics or players.",
                "Do not mention SQL queries.",
                "If ranking data is provided, explain the ranking naturally.",
                "When appropriate, compare players or teams.",
                "Highlight relevant statistics when useful.",
                "Use markdown lists when presenting multiple players.",
                "Keep the answer concise but informative.",
                "Generate 2-3 follow-up questions related to the current topic."
            ],
            "example": {
                "question": "Quem é a maior bloqueadora do campeonato?",
                "db_results": [
                    {
                        "player_name": "Carol",
                        "team": "Brazil",
                        "blocks": 58
                    }
                ],
                "answer": (
                    "A maior bloqueadora do campeonato é Carol, do Brasil, "
                    "com 58 bloqueios registrados até o momento."
                ),
                "follow_up_questions": [
                    "Quem é a segunda maior bloqueadora?",
                    "Qual seleção possui mais bloqueios no campeonato?",
                    "Quais são as melhores atacantes da competição?"
                ]
            }
        },
        ensure_ascii=False
    )


def get_user_prompt(
    question: str,
    query: str,
    db_results,
):

    return json.dumps(
        {
            "question": question,
            "query": query,
            "db_results": db_results,
        },
        ensure_ascii=False,
        default=str,
    )


def get_error_prompt(
    question: str,
    error: str,
):

    return json.dumps(
        {
            "question": question,
            "error": error,
            "task": (
                "Explain the error in a user-friendly way. "
                "Do not mention SQL or technical implementation details. "
                "Suggest 2 or 3 alternative questions."
            ),
        },
        ensure_ascii=False,
    )


def get_no_results_prompt(
    question: str,
):

    return json.dumps(
        {
            "question": question,
            "task": (
                "No matching data was found. "
                "Explain this naturally and suggest 2 or 3 alternative questions."
            ),
        },
        ensure_ascii=False,
    )


def get_multistep_prompt(
    original_question: str,
    steps: list,
):

    return json.dumps(
        {
            "original_question": original_question,
            "steps": steps,
            "task": (
                "Combine the results of all steps into a single coherent answer. "
                "Highlight comparisons, rankings and relevant patterns whenever possible."
            ),
        },
        ensure_ascii=False,
        default=str,
    )