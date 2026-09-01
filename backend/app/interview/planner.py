from typing import Any, List, Optional

from pydantic import BaseModel, Field


# ============================================================
# QUESTION PLAN
# ============================================================

class QuestionPlan(BaseModel):
    topic: str
    skill: str
    project: Optional[str] = None
    difficulty: str = "medium"
    question_type: str = "resume_project"

    # Main concept that the generator MUST focus on.
    focus: Optional[str] = None

    # Concepts that the generator should NOT repeat.
    avoid_concepts: List[str] = Field(default_factory=list)


# ============================================================
# QUESTION PLANNER
# ============================================================

class QuestionPlanner:

    TOTAL_QUESTIONS = 10

    # ========================================================
    # FIXED INTERVIEW COVERAGE
    # ========================================================
    #
    # Each question has a DIFFERENT primary concept.
    #
    # This prevents:
    #
    # Q1 -> evaluation
    # Q2 -> evaluation again
    #
    # or:
    #
    # Q4 -> BERT classification
    # Q5 -> BERT classification again
    #
    # The topic and focus are both important.
    # ========================================================

    QUESTION_SEQUENCE = [
        {
            "topic": "Machine Learning",
            "skill": "Machine Learning",
            "focus": (
                "model evaluation, baseline comparison, "
                "class imbalance, and error analysis"
            ),
        },
        {
            "topic": "Python",
            "skill": "Python",
            "focus": (
                "Python performance optimization, "
                "vectorization, batching, profiling, "
                "and memory-efficient preprocessing"
            ),
        },
        {
            "topic": "NLP",
            "skill": "NLP",
            "focus": (
                "text preprocessing, normalization, "
                "noisy text, emojis, special characters, "
                "negation, sarcasm, and preprocessing decisions"
            ),
        },
        {
            "topic": "BERT",
            "skill": "BERT",
            "focus": (
                "BERT classification architecture, "
                "[CLS] representation, dropout, "
                "linear classification head, and output dimensions"
            ),
        },
        {
            "topic": "Transformers",
            "skill": "Transformers",
            "focus": (
                "self-attention mechanism, attention complexity, "
                "query-key-value computation, sequence length, "
                "and transformer memory requirements"
            ),
        },
        {
            "topic": "Deep Learning",
            "skill": "Deep Learning",
            "focus": (
                "training stability, gradient clipping, "
                "learning-rate warmup, learning-rate scheduling, "
                "and fine-tuning strategy"
            ),
        },
        {
            "topic": "RAG",
            "skill": "RAG",
            "focus": (
                "retrieval pipeline, embeddings, vector database, "
                "similarity search, context selection, "
                "reranking, and handling irrelevant or conflicting context"
            ),
        },
        {
            "topic": "FastAPI",
            "skill": "FastAPI",
            "focus": (
                "production inference API design, "
                "model lifecycle, request validation, "
                "concurrency, batching, and inference performance"
            ),
        },
        {
            "topic": "Docker",
            "skill": "Docker",
            "focus": (
                "Dockerfile design, base image selection, "
                "dependency management, model packaging, "
                "image optimization, ports, health checks, "
                "security, and Uvicorn startup"
            ),
        },
        {
            "topic": "AWS",
            "skill": "AWS",
            "focus": (
                "cloud deployment architecture, SageMaker, "
                "ECR, scalable inference, autoscaling, "
                "CloudWatch monitoring, cold starts, "
                "and production reliability"
            ),
        },
    ]

    # Backward compatibility.
    QUESTION_TOPICS = QUESTION_SEQUENCE

    # ========================================================
    # CONCEPTS TO AVOID FOR EACH QUESTION
    # ========================================================
    #
    # These are deliberately specific.
    #
    # The generator should NOT use these as the primary focus.
    # ========================================================

    QUESTION_AVOID_CONCEPTS = {

        1: [
            "basic BERT fine-tuning",
            "tokenization implementation",
            "padding and truncation",
            "classification head architecture",
            "self-attention implementation",
            "gradient clipping",
            "learning-rate warmup",
            "RAG retrieval",
            "FastAPI endpoint",
            "Dockerfile",
            "AWS deployment",
        ],

        2: [
            "basic BERT tokenization",
            "classification head",
            "BERT fine-tuning",
            "self-attention theory",
            "sentiment evaluation metrics",
            "gradient clipping",
            "RAG",
            "FastAPI",
            "Docker",
            "AWS",
        ],

        3: [
            "basic tokenizer usage",
            "input_ids explanation",
            "attention_mask explanation",
            "batch tokenization implementation",
            "Python performance optimization",
            "DataLoader optimization",
            "BERT classification head",
            "gradient clipping",
            "RAG vector database",
            "FastAPI validation",
            "Docker",
            "AWS",
        ],

        4: [
            "generic BERT fine-tuning",
            "basic tokenization",
            "padding and truncation",
            "attention mask",
            "general sentiment metrics",
            "Python preprocessing",
            "self-attention theory",
            "gradient clipping",
            "RAG",
            "FastAPI",
            "Docker",
            "AWS",
        ],

        5: [
            "BERT classification head",
            "basic tokenization",
            "general sentiment evaluation",
            "dropout classification head",
            "Python preprocessing",
            "NLP cleaning",
            "RAG retrieval",
            "FastAPI",
            "Docker",
            "AWS",
        ],

        6: [
            "classification head architecture",
            "basic tokenization",
            "basic attention explanation",
            "BERT [CLS] representation",
            "general NLP preprocessing",
            "RAG retrieval",
            "FastAPI request validation",
            "Dockerfile",
            "AWS deployment",
        ],

        7: [
            "generic BERT classification",
            "basic tokenization",
            "classification head",
            "gradient clipping",
            "learning-rate warmup",
            "general sentiment evaluation",
            "FastAPI",
            "Docker",
            "AWS",
        ],

        8: [
            "BERT architecture",
            "self-attention theory",
            "basic tokenization",
            "classification head",
            "gradient clipping",
            "learning-rate warmup",
            "RAG retrieval architecture",
            "Dockerfile",
            "AWS deployment",
        ],

        9: [
            "FastAPI endpoint design",
            "Pydantic validation",
            "BERT inference architecture",
            "async endpoint basics",
            "BERT classification head",
            "basic tokenization",
            "AWS deployment",
            "SageMaker",
        ],

        10: [
            "basic FastAPI endpoint design",
            "basic Dockerfile explanation",
            "BERT classification head",
            "basic tokenization",
            "Pydantic validation",
            "local inference",
            "generic Python preprocessing",
        ],
    }

    # ========================================================
    # FIRST QUESTION
    # ========================================================

    def select_first_question(
        self,
        candidate: Any,
    ) -> QuestionPlan:

        return self.select_question(
            candidate=candidate,
            question_number=1,
            previous_questions=[],
        )

    # ========================================================
    # NEXT MAIN QUESTION
    # ========================================================

    def select_next_question(
        self,
        candidate: Any,
        target_role: Optional[str] = None,
        session: Optional[dict] = None,
        question_number: Optional[int] = None,
        previous_questions: Optional[list] = None,
        previous_evaluations: Optional[list] = None,
        previous_session_questions: Optional[list] = None,
    ) -> Optional[QuestionPlan]:

        previous_questions = (
            previous_questions
            if previous_questions is not None
            else []
        )

        previous_evaluations = (
            previous_evaluations
            if previous_evaluations is not None
            else []
        )

        previous_session_questions = (
            previous_session_questions
            if previous_session_questions is not None
            else []
        )

        # ----------------------------------------------------
        # Determine question number
        # ----------------------------------------------------

        if question_number is None:

            if session is not None:

                stored_count = session.get(
                    "question_count"
                )

                if isinstance(
                    stored_count,
                    int,
                ):
                    question_number = (
                        stored_count + 1
                    )

                else:

                    completed_questions = session.get(
                        "questions",
                        [],
                    )

                    question_number = (
                        len(completed_questions) + 1
                    )

            elif previous_questions:

                question_number = (
                    len(previous_questions) + 1
                )

            else:

                question_number = 1

        # ----------------------------------------------------
        # Safely convert question number
        # ----------------------------------------------------

        try:

            question_number = int(
                question_number
            )

        except (
            TypeError,
            ValueError,
        ):

            question_number = 1

        # ----------------------------------------------------
        # Interview finished
        # ----------------------------------------------------

        if question_number > self.TOTAL_QUESTIONS:

            return None

        if question_number < 1:

            question_number = 1

        # ----------------------------------------------------
        # Combine current and previous session history
        # ----------------------------------------------------

        history = list(
            previous_questions
        )

        history.extend(
            previous_session_questions
        )

        # ----------------------------------------------------
        # Select deterministic question plan
        # ----------------------------------------------------

        return self.select_question(
            candidate=candidate,
            question_number=question_number,
            previous_questions=history,
        )

    # ========================================================
    # SELECT QUESTION
    # ========================================================

    def select_question(
        self,
        candidate: Any,
        question_number: int,
        previous_questions: Optional[list] = None,
    ) -> QuestionPlan:

        previous_questions = (
            previous_questions
            if previous_questions is not None
            else []
        )

        # ----------------------------------------------------
        # Normalize question number
        # ----------------------------------------------------

        try:

            question_number = int(
                question_number
            )

        except (
            TypeError,
            ValueError,
        ):

            question_number = 1

        if question_number < 1:

            question_number = 1

        if question_number > self.TOTAL_QUESTIONS:

            raise ValueError(
                "Interview has already reached "
                f"the maximum of {self.TOTAL_QUESTIONS} "
                "questions."
            )

        # ----------------------------------------------------
        # Get sequence configuration
        # ----------------------------------------------------

        selected = self.QUESTION_SEQUENCE[
            question_number - 1
        ]

        # ----------------------------------------------------
        # Find relevant project
        # ----------------------------------------------------

        project = self._extract_project_for_topic(
            candidate=candidate,
            topic=selected["topic"],
        )

        # ----------------------------------------------------
        # Start avoid list
        # ----------------------------------------------------

        avoid_concepts = list(
            self.QUESTION_AVOID_CONCEPTS.get(
                question_number,
                [],
            )
        )

        # ----------------------------------------------------
        # Add previously tested concepts
        # ----------------------------------------------------

        previous_concepts = (
            self._extract_previous_concepts(
                previous_questions
            )
        )

        for concept in previous_concepts:

            if concept not in avoid_concepts:

                avoid_concepts.append(
                    concept
                )

        # ----------------------------------------------------
        # Add previous question texts.
        #
        # This is useful because the question generator can
        # compare the new question against previous questions
        # and avoid semantic repetition.
        # ----------------------------------------------------

        previous_question_texts = (
            self._extract_previous_question_texts(
                previous_questions
            )
        )

        for question in previous_question_texts:

            if question not in avoid_concepts:

                avoid_concepts.append(
                    question
                )

        # ----------------------------------------------------
        # Return plan
        # ----------------------------------------------------

        return QuestionPlan(
            topic=selected["topic"],
            skill=selected["skill"],
            project=project,
            difficulty="medium",
            question_type="resume_project",
            focus=selected["focus"],
            avoid_concepts=avoid_concepts,
        )

    # ========================================================
    # EXTRACT PREVIOUS CONCEPTS
    # ========================================================

    def _extract_previous_concepts(
        self,
        previous_questions: list,
    ) -> List[str]:

        concepts = []

        for item in previous_questions:

            question_text = None

            # ------------------------------------------------
            # Dictionary
            # ------------------------------------------------

            if isinstance(
                item,
                dict,
            ):

                question_text = (
                    item.get("question")
                    or item.get("question_text")
                )

                focus = item.get(
                    "focus"
                )

                if focus:

                    concepts.append(
                        str(focus)
                    )

                tested_concept = item.get(
                    "concept"
                )

                if tested_concept:

                    concepts.append(
                        str(tested_concept)
                    )

                # Some implementations store the generated
                # question inside a nested object.
                nested_question = item.get(
                    "question_data"
                )

                if isinstance(
                    nested_question,
                    dict,
                ):

                    nested_focus = nested_question.get(
                        "focus"
                    )

                    if nested_focus:

                        concepts.append(
                            str(nested_focus)
                        )

            # ------------------------------------------------
            # Object / Pydantic
            # ------------------------------------------------

            else:

                question_text = getattr(
                    item,
                    "question",
                    None,
                )

                if not question_text:

                    question_text = getattr(
                        item,
                        "question_text",
                        None,
                    )

                focus = getattr(
                    item,
                    "focus",
                    None,
                )

                if focus:

                    concepts.append(
                        str(focus)
                    )

                tested_concept = getattr(
                    item,
                    "concept",
                    None,
                )

                if tested_concept:

                    concepts.append(
                        str(tested_concept)
                    )

            # ------------------------------------------------
            # Store actual question as signal
            # ------------------------------------------------

            if question_text:

                text = str(
                    question_text
                ).strip()

                if text:

                    concepts.append(
                        text
                    )

        # ----------------------------------------------------
        # Remove duplicates
        # ----------------------------------------------------

        unique = []

        seen = set()

        for concept in concepts:

            normalized = (
                self._normalize_text(
                    concept
                )
            )

            if not normalized:

                continue

            if normalized in seen:

                continue

            seen.add(
                normalized
            )

            unique.append(
                concept
            )

        return unique

    # ========================================================
    # EXTRACT PREVIOUS QUESTION TEXTS
    # ========================================================

    def _extract_previous_question_texts(
        self,
        previous_questions: list,
    ) -> List[str]:

        questions = []

        for item in previous_questions:

            question_text = None

            if isinstance(
                item,
                dict,
            ):

                question_text = (
                    item.get("question")
                    or item.get("question_text")
                )

                # Handle nested question object.
                if isinstance(
                    question_text,
                    dict,
                ):

                    question_text = (
                        question_text.get("question")
                        or question_text.get("text")
                    )

            else:

                question_text = getattr(
                    item,
                    "question",
                    None,
                )

                if not question_text:

                    question_text = getattr(
                        item,
                        "question_text",
                        None,
                    )

            if question_text:

                text = str(
                    question_text
                ).strip()

                if text:

                    questions.append(
                        text
                    )

        return questions

    # ========================================================
    # PROJECT SELECTION
    # ========================================================

    def _extract_project_for_topic(
        self,
        candidate: Any,
        topic: str,
    ) -> Optional[str]:

        projects = self._extract_projects(
            candidate
        )

        if not projects:

            return None

        topic_lower = (
            str(topic)
            .strip()
            .lower()
        )

        topic_keywords = {

            "machine learning": [
                "machine learning",
                "machine-learning",
                "ml",
                "classification",
                "regression",
                "prediction",
                "forecast",
                "model",
                "evaluation",
            ],

            "python": [
                "python",
                "pandas",
                "numpy",
                "fastapi",
                "script",
                "backend",
                "preprocessing",
                "data processing",
            ],

            "nlp": [
                "nlp",
                "natural language",
                "text",
                "sentiment",
                "language",
                "tokenization",
                "text preprocessing",
                "text cleaning",
            ],

            "bert": [
                "bert",
                "bert-base",
                "bert model",
                "sentiment",
                "text classification",
                "classification head",
            ],

            "transformers": [
                "transformer",
                "transformers",
                "bert",
                "attention",
                "self attention",
                "hugging face",
                "llm",
            ],

            "deep learning": [
                "deep learning",
                "neural network",
                "cnn",
                "rnn",
                "lstm",
                "gru",
                "pytorch",
                "tensorflow",
                "gradient",
                "optimizer",
                "fine tuning",
            ],

            "rag": [
                "rag",
                "retrieval",
                "vector",
                "embedding",
                "vector database",
                "knowledge base",
                "semantic search",
                "faiss",
                "chroma",
            ],

            "fastapi": [
                "fastapi",
                "api",
                "rest",
                "backend",
                "endpoint",
                "uvicorn",
            ],

            "docker": [
                "docker",
                "container",
                "containerization",
                "deployment",
                "dockerfile",
            ],

            "aws": [
                "aws",
                "amazon web services",
                "ec2",
                "s3",
                "lambda",
                "cloud",
                "sagemaker",
                "ecs",
                "ecr",
            ],
        }

        keywords = topic_keywords.get(
            topic_lower,
            [topic_lower],
        )

        # ----------------------------------------------------
        # First pass:
        # Find explicitly related project
        # ----------------------------------------------------

        for project in projects:

            project_name, project_text = (
                self._project_to_text(
                    project
                )
            )

            if not project_name:

                continue

            for keyword in keywords:

                if keyword in project_text:

                    return project_name

        # ----------------------------------------------------
        # Safe fallback
        # ----------------------------------------------------

        first_project = projects[0]

        project_name, _ = (
            self._project_to_text(
                first_project
            )
        )

        return project_name

    # ========================================================
    # PROJECT -> NAME + SEARCHABLE TEXT
    # ========================================================

    def _project_to_text(
        self,
        project: Any,
    ):

        # ----------------------------------------------------
        # String project
        # ----------------------------------------------------

        if isinstance(
            project,
            str,
        ):

            return (
                project,
                project.lower(),
            )

        # ----------------------------------------------------
        # Dictionary project
        # ----------------------------------------------------

        if isinstance(
            project,
            dict,
        ):

            project_name = (
                project.get("name")
                or project.get("title")
                or project.get("project")
            )

            text_parts = []

            for key in [
                "name",
                "title",
                "project",
                "description",
                "technologies",
                "candidate_claims",
                "features",
                "responsibilities",
            ]:

                value = project.get(
                    key,
                    "",
                )

                if not value:

                    continue

                if isinstance(
                    value,
                    list,
                ):

                    text_parts.extend(
                        str(item)
                        for item in value
                    )

                else:

                    text_parts.append(
                        str(value)
                    )

            project_text = " ".join(
                text_parts
            ).lower()

            return (
                str(project_name)
                if project_name
                else None,
                project_text,
            )

        # ----------------------------------------------------
        # Pydantic / object project
        # ----------------------------------------------------

        project_name = getattr(
            project,
            "name",
            None,
        )

        if not project_name:

            project_name = getattr(
                project,
                "title",
                None,
            )

        if not project_name:

            project_name = getattr(
                project,
                "project",
                None,
            )

        text_parts = []

        for attribute in [
            "name",
            "title",
            "project",
            "description",
            "technologies",
            "candidate_claims",
            "features",
            "responsibilities",
        ]:

            value = getattr(
                project,
                attribute,
                None,
            )

            if not value:

                continue

            if isinstance(
                value,
                list,
            ):

                text_parts.extend(
                    str(item)
                    for item in value
                )

            else:

                text_parts.append(
                    str(value)
                )

        project_text = " ".join(
            text_parts
        ).lower()

        return (
            str(project_name)
            if project_name
            else None,
            project_text,
        )

    # ========================================================
    # EXTRACT PROJECTS
    # ========================================================

    def _extract_projects(
        self,
        candidate: Any,
    ) -> List[Any]:

        if candidate is None:

            return []

        # ----------------------------------------------------
        # Dictionary candidate
        # ----------------------------------------------------

        if isinstance(
            candidate,
            dict,
        ):

            projects = candidate.get(
                "projects",
                [],
            )

            if isinstance(
                projects,
                list,
            ):

                return projects

            return []

        # ----------------------------------------------------
        # Pydantic / object candidate
        # ----------------------------------------------------

        projects = getattr(
            candidate,
            "projects",
            None,
        )

        if not projects:

            return []

        if isinstance(
            projects,
            list,
        ):

            return projects

        try:

            return list(
                projects
            )

        except TypeError:

            return []

    # ========================================================
    # EXTRACT FIRST PROJECT
    # ========================================================

    def _extract_project(
        self,
        candidate: Any,
    ) -> Optional[str]:

        projects = self._extract_projects(
            candidate
        )

        if not projects:

            return None

        project_name, _ = (
            self._project_to_text(
                projects[0]
            )
        )

        return project_name

    # ========================================================
    # EXTRACT SKILLS
    # ========================================================

    def _extract_skills(
        self,
        candidate: Any,
    ) -> List[str]:

        if candidate is None:

            return []

        # ----------------------------------------------------
        # Dictionary candidate
        # ----------------------------------------------------

        if isinstance(
            candidate,
            dict,
        ):

            technical_skills = candidate.get(
                "technical_skills",
                [],
            )

            if technical_skills:

                return [
                    str(skill).strip()
                    for skill in technical_skills
                    if skill
                ]

            skills = candidate.get(
                "skills",
                [],
            )

            if skills:

                return [
                    str(skill).strip()
                    for skill in skills
                    if skill
                ]

            return []

        # ----------------------------------------------------
        # Pydantic / object candidate
        # ----------------------------------------------------

        technical_skills = getattr(
            candidate,
            "technical_skills",
            None,
        )

        if technical_skills:

            return [
                str(skill).strip()
                for skill in technical_skills
                if skill
            ]

        skills = getattr(
            candidate,
            "skills",
            None,
        )

        if skills:

            return [
                str(skill).strip()
                for skill in skills
                if skill
            ]

        return []

    # ========================================================
    # FIND MATCHING SKILL
    # ========================================================

    def _find_matching_skill(
        self,
        skills: List[str],
        preferred: List[str],
    ) -> Optional[str]:

        normalized = {}

        for skill in skills:

            if not skill:

                continue

            value = str(
                skill
            ).strip()

            normalized[
                value.lower()
            ] = value

        # ----------------------------------------------------
        # Exact match
        # ----------------------------------------------------

        for preferred_skill in preferred:

            key = (
                preferred_skill
                .strip()
                .lower()
            )

            if key in normalized:

                return normalized[key]

        # ----------------------------------------------------
        # Partial match
        # ----------------------------------------------------

        for skill_key, original in normalized.items():

            for preferred_skill in preferred:

                preferred_lower = (
                    preferred_skill
                    .strip()
                    .lower()
                )

                if (
                    preferred_lower in skill_key
                    or skill_key in preferred_lower
                ):

                    return original

        return None

    # ========================================================
    # SKILL -> TOPIC
    # ========================================================

    def _skill_to_topic(
        self,
        skill: str,
    ) -> str:

        if not skill:

            return "Machine Learning"

        mapping = {
            "bert": "BERT",
            "transformers": "Transformers",
            "machine learning": "Machine Learning",
            "nlp": "NLP",
            "deep learning": "Deep Learning",
            "rag": "RAG",
            "fastapi": "FastAPI",
            "docker": "Docker",
            "aws": "AWS",
            "python": "Python",
        }

        normalized = (
            str(skill)
            .strip()
            .lower()
        )

        return mapping.get(
            normalized,
            str(skill).strip(),
        )

    # ========================================================
    # NORMALIZE TEXT
    # ========================================================

    def _normalize_text(
        self,
        value: Any,
    ) -> str:

        if value is None:

            return ""

        return (
            str(value)
            .strip()
            .lower()
            .replace("_", " ")
            .replace("-", " ")
        )

    # ========================================================
    # EXTRACT USED SKILLS
    # ========================================================

    def _extract_used_skills(
        self,
        previous_questions: list,
    ) -> List[str]:

        used = []

        for item in previous_questions:

            if isinstance(
                item,
                dict,
            ):

                skill = item.get(
                    "skill"
                )

            else:

                skill = getattr(
                    item,
                    "skill",
                    None,
                )

            if skill:

                used.append(
                    str(skill)
                )

        return used

    # ========================================================
    # EXTRACT USED TOPICS
    # ========================================================

    def _extract_used_topics(
        self,
        previous_questions: list,
    ) -> List[str]:

        used = []

        for item in previous_questions:

            if isinstance(
                item,
                dict,
            ):

                topic = item.get(
                    "topic"
                )

            else:

                topic = getattr(
                    item,
                    "topic",
                    None,
                )

            if topic:

                used.append(
                    str(topic)
                )

        return used

    # ========================================================
    # CHECK ALREADY USED
    # ========================================================

    def _already_used(
        self,
        skill: str,
        used_skills: List[str],
    ) -> bool:

        normalized_skill = (
            self._normalize_text(
                skill
            )
        )

        for used in used_skills:

            if (
                normalized_skill
                == self._normalize_text(
                    used
                )
            ):

                return True

        return False