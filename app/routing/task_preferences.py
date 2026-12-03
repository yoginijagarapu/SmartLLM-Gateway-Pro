
"""
Configurable provider suitability scores for each task category.

Scores range from 0.0 to 1.0.
A default of 1.0 means no preference is applied.
"""

TASK_PROVIDER_FIT = {
    "coding": {},
    "reasoning": {},
    "simple": {},
    "general": {}
}


def get_task_fit_score(
    task_type: str,
    provider_name: str
) -> float:
    """
    Return the configured suitability score.

    Unknown tasks and providers receive a neutral score.
    """

    task_preferences = TASK_PROVIDER_FIT.get(
        task_type,
        {}
    )

    fit_score = task_preferences.get(
        provider_name,
        1.0
    )

    if not isinstance(fit_score, (int, float)):
        raise ValueError(
            "Task fit score must be a number."
        )

    if not 0.0 <= fit_score <= 1.0:
        raise ValueError(
            "Task fit score must be between 0.0 and 1.0."
        )

    return float(fit_score)
