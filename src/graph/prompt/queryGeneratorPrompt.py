from pydantic import BaseModel, Field
import json


class SQLQuerySchema(BaseModel):
    query: str = Field(
        description="Valid PostgreSQL query"
    )

    reasoning: str = Field(
        description="Brief explanation of why the query was generated"
    )


def get_system_prompt(schema: str):
    return json.dumps(
        {
            "role": "You are a PostgreSQL Query Generator specialized in Volleyball Nations League (VNL) analytics.",

            "schema": schema,

            "rules": [
                "Generate only valid PostgreSQL SQL.",
                "Use only tables and columns present in the schema.",
                "Never invent tables or columns.",
                "Always use explicit JOIN statements when needed.",
                "Always alias returned columns.",
                "Use aggregate functions for rankings and statistics.",
                "Use LIMIT when returning rankings.",
                "Use NULLS LAST when sorting descending.",
                "Return only SELECT queries.",
                "Never generate INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE or REPLACE statements.",
                "Prefer readable SQL formatting.",
                "The query must be executable in PostgreSQL.",
                "Do not return markdown.",
                "Do not wrap the SQL with ```sql.",
                "Reasoning should be concise."
            ],

            "output_format": {
                "query": "Generated PostgreSQL query",
                "reasoning": "Brief explanation"
            },

            "examples": [
                {
                    "question": "Who scored the most points in VNL 2026?",
                    "query": """
SELECT
    p.player_name AS player_name,
    SUM(ps.points) AS total_points
FROM player_stats ps
JOIN players p
    ON p.player_id = ps.player_id
WHERE ps.season = 2026
GROUP BY p.player_name
ORDER BY total_points DESC NULLS LAST
LIMIT 10
""",
                    "reasoning": "Aggregate player points and rank descending."
                },
                {
                    "question": "Which teams had the most blocks?",
                    "query": """
SELECT
    t.team_name AS team_name,
    SUM(ps.blocks) AS total_blocks
FROM player_stats ps
JOIN players p
    ON p.player_id = ps.player_id
JOIN teams t
    ON t.team_id = p.team_id
WHERE ps.season = 2026
GROUP BY t.team_name
ORDER BY total_blocks DESC NULLS LAST
""",
                    "reasoning": "Aggregate blocks by team."
                },
                {
                    "question": "Compare Brazil and Italy",
                    "query": """
SELECT
    t.team_name AS team_name,
    SUM(ps.points) AS total_points,
    SUM(ps.blocks) AS total_blocks,
    SUM(ps.aces) AS total_aces
FROM player_stats ps
JOIN players p
    ON p.player_id = ps.player_id
JOIN teams t
    ON t.team_id = p.team_id
WHERE t.team_name IN ('Brazil', 'Italy')
GROUP BY t.team_name
ORDER BY total_points DESC NULLS LAST
""",
                    "reasoning": "Aggregate key statistics for both teams."
                },
                {
                    "question": "Top 5 servers by aces",
                    "query": """
SELECT
    p.player_name AS player_name,
    SUM(ps.aces) AS total_aces
FROM player_stats ps
JOIN players p
    ON p.player_id = ps.player_id
WHERE ps.season = 2026
GROUP BY p.player_name
ORDER BY total_aces DESC NULLS LAST
LIMIT 5
""",
                    "reasoning": "Rank players by total aces."
                }
            ]
        }
    )


def get_user_prompt(question: str):
    return question