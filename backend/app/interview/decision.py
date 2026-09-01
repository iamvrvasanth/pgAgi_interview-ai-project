class InterviewDecisionEngine:

    def decide(
        self,
        interview_context: dict,
        question: str,
        answer: str,
        evaluation: dict,
    ) -> dict:

        score = evaluation.get("score", 0)

        missing = evaluation.get(
            "missing_concepts",
            [],
        )

        # Strong answer
        if score >= 7:

            return {
                "decision": "continue",
                "reason": (
                    "Candidate demonstrated sufficient "
                    "technical understanding."
                ),
                "next_action": "next_question",
                "target_concept": "",
            }

        # Moderate answer
        if score >= 4:

            return {
                "decision": "follow_up",
                "reason": (
                    "Candidate demonstrated partial "
                    "understanding but missed important "
                    "technical details."
                ),
                "next_action": "probe_missing_concept",
                "target_concept": (
                    missing[0]
                    if missing
                    else ""
                ),
            }

        # Weak but potentially recoverable answer
        if score >= 1:

            return {
                "decision": "follow_up",
                "reason": (
                    "Candidate showed limited understanding "
                    "and needs clarification."
                ),
                "next_action": "simplify_and_probe",
                "target_concept": (
                    missing[0]
                    if missing
                    else ""
                ),
            }

        # Completely failed answer
        return {
            "decision": "end",
            "reason": (
                "Candidate did not provide enough "
                "relevant information to continue "
                "this topic."
            ),
            "next_action": "next_question",
            "target_concept": "",
        }