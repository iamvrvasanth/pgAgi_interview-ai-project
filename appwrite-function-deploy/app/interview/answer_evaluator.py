from app.llm.gemini import GeminiClient


class InterviewAnswerEvaluator:

    def __init__(self):
        self.gemini = GeminiClient()

    def evaluate(
        self,
        interview_context: dict,
        question: str,
        answer: str,
    ) -> dict:

        # =================================================
        # 1. Extract interview context
        # =================================================

        candidate = interview_context.get(
            "candidate",
            {},
        )

        # CandidateProfile (Pydantic) -> dict
        if hasattr(candidate, "model_dump"):
            candidate = candidate.model_dump()

        elif hasattr(candidate, "dict"):
            candidate = candidate.dict()

        elif not isinstance(candidate, dict):
            candidate = {}

        # -------------------------------------------------
        # Project
        # -------------------------------------------------

        project = interview_context.get(
            "project"
        )

        # Convert Pydantic project -> dict
        if hasattr(project, "model_dump"):
            project = project.model_dump()

        elif hasattr(project, "dict"):
            project = project.dict()

        # -------------------------------------------------
        # Question plan
        # -------------------------------------------------

        plan = interview_context.get(
            "question_plan",
            {},
        )

        if hasattr(plan, "model_dump"):
            plan = plan.model_dump()

        elif hasattr(plan, "dict"):
            plan = plan.dict()

        elif not isinstance(plan, dict):
            plan = {}

        # -------------------------------------------------
        # Retrieved knowledge
        # -------------------------------------------------

        knowledge = interview_context.get(
            "retrieved_knowledge",
            [],
        )

        # =================================================
        # 2. Build candidate evidence
        # =================================================

        candidate_evidence = f"""
Candidate name:
{candidate.get("name", "")}

Target role:
{candidate.get("target_role", "")}

Technical skills:
{candidate.get("technical_skills", [])}

Professional skills:
{candidate.get("professional_skills", [])}
"""

        # =================================================
        # 3. Build project evidence
        # =================================================

        project_evidence = ""

        if project:

            project_evidence = f"""
Project name:
{project.get("name", "")}

Project description:
{project.get("description", "")}

Technologies explicitly mentioned:
{project.get("technologies", [])}

Candidate claims explicitly mentioned:
{project.get("candidate_claims", [])}
"""

        else:

            project_evidence = """
No selected project evidence is available.
"""

        # =================================================
        # 4. Build RAG technical knowledge
        # =================================================

        rag_items = []

        for item in knowledge:

            # Handle possible Pydantic retrieval objects
            if hasattr(item, "model_dump"):
                item = item.model_dump()

            elif hasattr(item, "dict"):
                item = item.dict()

            if not isinstance(item, dict):
                continue

            text = item.get(
                "text",
                "",
            )

            page = item.get(
                "page"
            )

            chunk = item.get(
                "chunk"
            )

            if text and text.strip():

                rag_items.append(
                    f"""
[Page: {page} | Chunk: {chunk}]
{text}
"""
                )

        rag_context = "\n".join(
            rag_items
        )

        if not rag_context:

            rag_context = """
No retrieved technical knowledge available.
"""

        # =================================================
        # 5. Evaluation prompt
        # =================================================

        prompt = f"""
You are an experienced AI/ML technical interviewer.

Your job is to evaluate a candidate's answer to ONE
specific interview question.

The evaluation must be fair, evidence-grounded,
question-focused, and conversational.

==================================================
INTERVIEW QUESTION
==================================================

{question}


==================================================
CANDIDATE ANSWER
==================================================

{answer}


==================================================
QUESTION PLAN
==================================================

Topic:
{plan.get("topic", "")}

Skill:
{plan.get("skill", "")}

Question type:
{plan.get("question_type", "")}

Difficulty:
{plan.get("difficulty", "")}


==================================================
CANDIDATE EVIDENCE
==================================================

{candidate_evidence}


==================================================
PROJECT EVIDENCE
==================================================

{project_evidence}


==================================================
RETRIEVED TECHNICAL KNOWLEDGE
==================================================

{rag_context}


==================================================
EVALUATION RULES
==================================================

1. Evaluate the answer primarily against the actual
   interview question.

2. Determine whether the candidate actually answered
   what was asked.

3. Do not require every possible technical concept.

4. Do not assume implementation details.

5. Retrieved knowledge is background knowledge only.

6. Do not invent metrics, technologies, datasets,
   architectures, optimizers, tokenizers, or techniques.

7. Only identify technical issues when the candidate
   actually made a technically incorrect statement.

8. Missing concepts must be directly relevant to the
   question and reasonably expected.

9. Project grounding means connecting the answer to the
   candidate's actual project when appropriate.

10. If the answer is extremely short, explain what remains
    unanswered rather than inventing details.

==================================================
SCORING
==================================================

0-1:
No meaningful answer or completely irrelevant.

2-3:
Very limited answer.

4-5:
Partially answers the question.

6-7:
Correct and relevant with reasonable understanding.

8-9:
Strong technical and project-grounded answer.

10:
Excellent interview-quality answer.

==================================================
RETURN JSON ONLY
==================================================

Return exactly:

{{
    "score": 0,
    "technical_correctness": "weak",
    "relevance": "weak",
    "depth": "weak",
    "clarity": "weak",
    "project_grounding": "weak",
    "strengths": [],
    "missing_concepts": [],
    "technical_issues": [],
    "unsupported_claims": [],
    "feedback": "",
    "ideal_answer_points": [],
    "follow_up_question": "",
    "follow_up_reason": ""
}}

Allowed values:

technical_correctness:
"strong", "moderate", "weak"

relevance:
"strong", "moderate", "weak"

depth:
"strong", "moderate", "weak"

clarity:
"strong", "moderate", "weak"

project_grounding:
"strong", "moderate", "weak"

Score must be an integer from 0 to 10.
"""

        # =================================================
        # 6. Call Gemini
        # =================================================

        result = self.gemini.generate_json(
            prompt
        )

        # =================================================
        # 7. Basic validation
        # =================================================

        if not isinstance(result, dict):

            return {
                "score": 0,
                "technical_correctness": "weak",
                "relevance": "weak",
                "depth": "weak",
                "clarity": "weak",
                "project_grounding": "weak",
                "strengths": [],
                "missing_concepts": [],
                "technical_issues": [],
                "unsupported_claims": [],
                "feedback": "Unable to evaluate the answer.",
                "ideal_answer_points": [],
                "follow_up_question": "",
                "follow_up_reason": "",
            }

        # =================================================
        # 8. Validate score
        # =================================================

        try:

            score = int(
                result.get(
                    "score",
                    0,
                )
            )

        except (
            ValueError,
            TypeError,
        ):

            score = 0

        score = max(
            0,
            min(
                10,
                score,
            ),
        )

        result["score"] = score

        # =================================================
        # 9. Ensure list fields
        # =================================================

        list_fields = [
            "strengths",
            "missing_concepts",
            "technical_issues",
            "unsupported_claims",
            "ideal_answer_points",
        ]

        for field in list_fields:

            value = result.get(
                field,
                [],
            )

            if not isinstance(
                value,
                list,
            ):

                result[field] = [
                    str(value)
                ]

        # =================================================
        # 10. Clean follow-up question
        # =================================================

        follow_up = str(
            result.get(
                "follow_up_question",
                "",
            )
        ).strip()

        follow_up = (
            follow_up
            .strip('"')
            .strip("'")
        )

        if (
            follow_up
            and not follow_up.endswith("?")
        ):

            follow_up += "?"

        result["follow_up_question"] = (
            follow_up
        )

        return result