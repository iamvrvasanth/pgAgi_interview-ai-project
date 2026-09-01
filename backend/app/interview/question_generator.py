from app.llm.gemini import GeminiClient


class InterviewQuestionGenerator:

    def __init__(self):
        self.gemini = GeminiClient()

    # =========================================================
    # MAIN QUESTION GENERATOR
    # =========================================================

    def generate(
        self,
        interview_context: dict,
    ) -> dict:

        candidate = interview_context.get(
            "candidate",
            {},
        )

        plan = interview_context.get(
            "question_plan",
            {},
        )

        project = interview_context.get(
            "project",
        )

        knowledge = interview_context.get(
            "retrieved_knowledge",
            [],
        )

        previous_questions = interview_context.get(
            "previous_questions",
            [],
        )

        question_number = interview_context.get(
            "question_number",
        )

        total_questions = interview_context.get(
            "total_questions",
            10,
        )

        # -----------------------------------------------------
        # Candidate claims
        # -----------------------------------------------------

        project_claims = []

        if isinstance(project, dict):
            project_claims = project.get(
                "candidate_claims",
                [],
            )

        claims_text = "\n".join(
            f"- {claim}"
            for claim in project_claims
            if claim
        )

        if not claims_text:
            claims_text = (
                "No specific project claims available."
            )

        # -----------------------------------------------------
        # Previous questions
        # -----------------------------------------------------

        previous_text_parts = []

        for index, item in enumerate(
            previous_questions,
            start=1,
        ):

            if isinstance(item, dict):

                previous_text_parts.append(
                    f"{index}. "
                    f"Topic: {item.get('topic', '')} | "
                    f"Skill: {item.get('skill', '')} | "
                    f"Question Type: {item.get('question_type', '')} | "
                    f"Question: {item.get('question', '')}"
                )

            elif isinstance(item, str):

                previous_text_parts.append(
                    f"{index}. {item}"
                )

        previous_text = "\n".join(
            previous_text_parts
        )

        if not previous_text:
            previous_text = (
                "No previous questions. This is the first question."
            )

        # -----------------------------------------------------
        # Extract previously covered concepts
        #
        # This gives the LLM an explicit reminder that it must
        # choose a DIFFERENT angle instead of merely changing
        # the wording.
        # -----------------------------------------------------

        covered_concepts = []

        for item in previous_questions:

            if not isinstance(item, dict):
                continue

            question = item.get(
                "question",
                "",
            )

            topic = item.get(
                "topic",
                "",
            )

            skill = item.get(
                "skill",
                "",
            )

            if question:

                covered_concepts.append(
                    f"- Topic: {topic} | "
                    f"Skill: {skill} | "
                    f"Previously covered: {question}"
                )

        covered_concepts_text = "\n".join(
            covered_concepts
        )

        if not covered_concepts_text:
            covered_concepts_text = (
                "No concepts have been covered yet."
            )

        # -----------------------------------------------------
        # RAG knowledge
        # -----------------------------------------------------

        rag_context = []

        for item in knowledge:

            if not isinstance(item, dict):
                continue

            page = item.get(
                "page",
                "unknown",
            )

            chunk = item.get(
                "chunk",
                "unknown",
            )

            text = item.get(
                "text",
                "",
            )

            if text:

                rag_context.append(
                    f"[Page {page}, Chunk {chunk}]\n{text}"
                )

        rag_text = "\n\n".join(
            rag_context
        )

        if not rag_text:

            rag_text = (
                "No retrieved technical knowledge available."
            )

        # -----------------------------------------------------
        # Build prompt
        # -----------------------------------------------------

        prompt = f"""
You are an experienced AI/ML technical interviewer.

Your ONLY job is to generate the wording of ONE interview
question based on the QUESTION PLAN supplied by the planner.

The planner has already decided the topic, skill, project,
difficulty, and question type.

Do NOT redesign the interview plan.

Do NOT choose a different topic.

Do NOT choose a different skill.

Do NOT generate multiple questions.

=========================================================
INTERVIEW STATE
=========================================================

Question number:
{question_number}

Total questions:
{total_questions}

=========================================================
CANDIDATE
=========================================================

Name:
{candidate.get("name", "")}

Target role:
{candidate.get("target_role", "")}

=========================================================
QUESTION PLAN — MUST FOLLOW
=========================================================

Topic:
{plan.get("topic", "")}

Skill:
{plan.get("skill", "")}

Project:
{plan.get("project", "")}

Difficulty:
{plan.get("difficulty", "")}

Question type:
{plan.get("question_type", "")}

=========================================================
PROJECT
=========================================================

{project}

=========================================================
CANDIDATE CLAIMS
=========================================================

{claims_text}

=========================================================
PREVIOUS QUESTIONS
=========================================================

{previous_text}

=========================================================
PREVIOUSLY COVERED CONCEPTS
=========================================================

{covered_concepts_text}

=========================================================
TECHNICAL REFERENCE
=========================================================

{rag_text}

=========================================================
CORE RESPONSIBILITY
=========================================================

Generate ONE practical interview question that matches:

TOPIC = {plan.get("topic", "")}

SKILL = {plan.get("skill", "")}

PROJECT = {plan.get("project", "")}

The topic and skill are fixed.

However, the technical ANGLE must be different from
previously asked questions.

=========================================================
STRICT ANTI-REPETITION SYSTEM
=========================================================

This is extremely important.

You must avoid repetition at THREE levels:

LEVEL 1 — EXACT REPETITION

Never repeat an identical previous question.

LEVEL 2 — PARAPHRASE REPETITION

Never ask the same question using different wording.

Example:

Previous:
"How did you fine-tune BERT for sentiment classification?"

Do NOT ask:

"What was your approach to fine-tuning BERT?"

That is the same question.

LEVEL 3 — NARROW-CONCEPT REPETITION

Do NOT repeatedly ask about the same narrow concept.

Example:

If previous questions already covered:

- BERT fine-tuning
- BERT tokenization
- BERT classification head

do NOT ask another question about:

- BERT tokenizer configuration
- BERT input_ids
- BERT [CLS] representation

unless the planner specifically requires that exact concept.

Instead, select another relevant technical angle within
the planned skill.

=========================================================
QUESTION ANGLE DIVERSITY
=========================================================

When the same skill appears multiple times, rotate across
different technical dimensions where supported by evidence.

Possible dimensions include:

1. Architecture
2. Implementation
3. Optimization
4. Performance
5. Memory
6. Data handling
7. Evaluation
8. Error analysis
9. Debugging
10. Scalability
11. Deployment
12. Reliability
13. Trade-offs
14. Production challenges
15. Design decisions
16. Failure handling

Do NOT force these categories if the candidate evidence
does not support them.

Choose the most appropriate NEW angle.

=========================================================
EXAMPLE OF GOOD DIVERSITY
=========================================================

If these were already asked:

1. "How did you fine-tune BERT for sentiment classification?"
2. "How did you handle BERT tokenization?"
3. "How did you structure the classification head?"

A new BERT question could instead focus on:

- model debugging
- memory usage
- inference optimization
- error analysis
- handling long documents
- model evaluation
- deployment

provided the candidate evidence supports the topic.

=========================================================
IMPORTANT — DO NOT CONFUSE TOPIC WITH CONCEPT
=========================================================

The question must remain within the planner's topic and skill.

For example:

Topic = BERT
Skill = BERT

You may ask about a different BERT-related aspect.

Do NOT switch to:

- Docker
- AWS
- FastAPI
- SQL
- Python

unless those are the planner's assigned topic/skill.

=========================================================
RESUME GROUNDING
=========================================================

For resume_project questions:

1. Connect the question to the candidate's actual project
   whenever project evidence exists.

2. Never invent candidate experience.

3. Never claim that the candidate used a technology unless
   resume/project evidence supports it.

4. Do not assume implementation details.

5. Retrieved technical knowledge is reference material only.
   It does NOT prove candidate experience.

6. Never invent:

   - metrics
   - datasets
   - algorithms
   - architectures
   - hyperparameters
   - libraries
   - implementation details
   - cloud services
   - deployment methods

7. If evidence is limited, ask about the candidate's
   decision, challenge, or approach rather than assuming
   a specific implementation.

=========================================================
UNSUPPORTED BERT DETAILS
=========================================================

Do NOT assume the candidate used:

- [CLS]
- [SEP]
- WordPiece
- SentencePiece
- mBERT
- XLM-R
- AdamW
- a specific tokenizer
- a specific attention implementation
- a specific pooling strategy

unless candidate evidence explicitly supports it.

=========================================================
QUESTION QUALITY
=========================================================

Generate exactly ONE question.

Maximum 25 words.

Prefer 12-22 words.

Ask about ONE primary technical concept.

The question must sound natural when spoken by an interviewer.

The question should test practical project understanding,
not textbook memorization.

Prefer:

"How did you..."

"What challenge did you face..."

"How did you handle..."

"What approach did you take..."

"How did you optimize..."

"How did you evaluate..."

"What design decision did you make..."

Avoid generic textbook questions such as:

"What is BERT?"

"What is self-attention?"

"What is RAG?"

"What is FastAPI?"

=========================================================
DO NOT COMBINE CONCEPTS
=========================================================

Ask about ONE primary concept.

Do NOT combine unrelated concepts.

Do NOT use:

- "and how"
- "and why"
- "also explain"
- "as well as"
- "what are the advantages and disadvantages"

Do not create multi-part questions.

=========================================================
QUESTION NOVELTY CHECK
=========================================================

Before producing the final question, silently perform this
check:

1. Is the question within the planner topic?
2. Is the question within the planner skill?
3. Is it grounded in the project?
4. Has the same question already been asked?
5. Is it a paraphrase of an earlier question?
6. Does it focus on the same narrow concept?
7. Can a different supported technical angle be used?
8. Does it contain only ONE primary concept?

If questions 4, 5, or 6 are YES:

DO NOT output that question.

Choose another supported angle.

=========================================================
EXAMPLES
=========================================================

Planner:

Topic = BERT
Skill = BERT
Project = Sentiment Analysis

Previous:

"How did you fine-tune BERT for sentiment classification?"

Bad:

"What was your approach to fine-tuning BERT?"

Reason:
Paraphrase repetition.

Previous:

"How did you handle tokenization in BERT?"

Bad:

"What tokenizer did you use for BERT?"

Reason:
Same narrow concept.

Better:

"How did you handle incorrect sentiment predictions made by BERT in your project?"

This is a different technical angle.

=========================================================
OUTPUT
=========================================================

Return JSON only.

Use exactly:

{{
    "question": ""
}}

IMPORTANT:

The planner controls:

- topic
- skill
- project
- difficulty
- question_type

You only generate:

- question

Do NOT modify planner fields.
"""

        result = self.gemini.generate_json(
            prompt
        )

        # -----------------------------------------------------
        # Validate result
        # -----------------------------------------------------

        if not isinstance(
            result,
            dict,
        ):
            raise ValueError(
                "Question generator returned invalid JSON."
            )

        question = result.get(
            "question",
            "",
        )

        if not isinstance(
            question,
            str,
        ):
            question = ""

        question = question.strip()

        # Remove accidental surrounding quotes
        question = question.strip(
            '"'
        ).strip(
            "'"
        ).strip()

        if not question:
            raise ValueError(
                "Question generator returned an empty question."
            )

        # Ensure question mark
        if not question.endswith("?"):
            question += "?"

        # -----------------------------------------------------
        # Application-controlled metadata
        # -----------------------------------------------------

        return {
            "question": question,
            "topic": plan.get("topic"),
            "skill": plan.get("skill"),
            "project": plan.get("project"),
            "difficulty": plan.get("difficulty"),
            "question_type": plan.get("question_type"),
        }

    # =========================================================
    # FOLLOW-UP QUESTION GENERATOR
    # =========================================================

    def generate_follow_up(
        self,
        interview_context: dict,
        previous_question: dict,
        previous_answer: str,
        evaluation: dict,
        decision: dict,
    ) -> dict:

        plan = interview_context.get(
            "question_plan",
            {},
        )

        project = interview_context.get(
            "project",
        )

        previous_question_text = ""

        if isinstance(
            previous_question,
            dict,
        ):
            previous_question_text = (
                previous_question.get(
                    "question",
                    "",
                )
            )

        missing_concepts = evaluation.get(
            "missing_concepts",
            [],
        )

        feedback = evaluation.get(
            "feedback",
            "",
        )

        # -----------------------------------------------------
        # Previous questions for follow-up repetition control
        # -----------------------------------------------------

        previous_questions = interview_context.get(
            "previous_questions",
            [],
        )

        previous_questions_text = []

        for item in previous_questions:

            if isinstance(item, dict):

                q = item.get(
                    "question",
                    "",
                )

                if q:
                    previous_questions_text.append(
                        f"- {q}"
                    )

            elif isinstance(item, str):

                previous_questions_text.append(
                    f"- {item}"
                )

        previous_questions_text = "\n".join(
            previous_questions_text
        )

        if not previous_questions_text:
            previous_questions_text = (
                "No earlier questions available."
            )

        prompt = f"""
You are an experienced AI/ML technical interviewer.

Generate ONE short follow-up question.

The follow-up must stay on the SAME technical topic and
skill as the previous question.

=========================================================
CURRENT PLAN
=========================================================

Topic:
{plan.get("topic", "")}

Skill:
{plan.get("skill", "")}

Project:
{plan.get("project", "")}

Difficulty:
{plan.get("difficulty", "")}

=========================================================
PREVIOUS QUESTION
=========================================================

{previous_question_text}

=========================================================
CANDIDATE ANSWER
=========================================================

{previous_answer}

=========================================================
EVALUATION
=========================================================

{evaluation}

=========================================================
MISSING CONCEPTS
=========================================================

{missing_concepts}

=========================================================
FEEDBACK
=========================================================

{feedback}

=========================================================
PROJECT
=========================================================

{project}

=========================================================
EARLIER QUESTIONS
=========================================================

{previous_questions_text}

=========================================================
FOLLOW-UP PURPOSE
=========================================================

The follow-up should probe ONE specific gap or deeper aspect
of the candidate's previous answer.

Do not simply repeat the original question.

If the candidate's answer is strong, increase technical depth.

If the candidate's answer is weak, clarify the missing concept.

=========================================================
STRICT RULES
=========================================================

1. Generate exactly ONE question.

2. Maximum 22 words.

3. Prefer 12-18 words.

4. Ask about ONE concept only.

5. Stay on the same topic.

6. Stay on the same skill.

7. Directly relate the question to the candidate's answer.

8. Do not repeat the previous question.

9. Do not paraphrase the previous question.

10. Do not repeat a concept already sufficiently covered.

11. Do not introduce unsupported technologies.

12. Do not invent candidate experience.

13. Do not assume implementation details.

14. Use missing_concepts only when they are relevant and
    supported by the candidate's answer/project evidence.

15. Do not turn a missing concept into an assumption that
    the candidate actually implemented it.

16. Do not ask multiple questions.

17. Do not use:

    - "and how"
    - "and why"
    - "also explain"
    - "as well as"

=========================================================
NOVELTY CHECK
=========================================================

Before producing the question, silently verify:

- Same topic? YES
- Same skill? YES
- Based on previous answer? YES
- Different from previous question? YES
- Not a paraphrase? YES
- One primary concept? YES

If any answer is NO, regenerate internally.

=========================================================
OUTPUT
=========================================================

Return JSON only.

Use exactly:

{{
    "question": ""
}}
"""

        result = self.gemini.generate_json(
            prompt
        )

        if not isinstance(
            result,
            dict,
        ):
            raise ValueError(
                "Follow-up generator returned invalid JSON."
            )

        question = result.get(
            "question",
            "",
        )

        if not isinstance(
            question,
            str,
        ):
            question = ""

        question = question.strip()

        question = question.strip(
            '"'
        ).strip(
            "'"
        ).strip()

        if not question:
            raise ValueError(
                "Follow-up generator returned an empty question."
            )

        if not question.endswith("?"):
            question += "?"

        return {
            "question": question,
            "topic": plan.get("topic"),
            "skill": plan.get("skill"),
            "project": plan.get("project"),
            "difficulty": plan.get("difficulty"),
            "question_type": "follow_up",
        }