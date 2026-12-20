from app.models.schemas import (
    CandidateProfile,
    QuestionPlan,
)


class InterviewContextBuilder:

    def build(
        self,
        candidate: CandidateProfile,
        plan: QuestionPlan,
        retrieval_result: dict,
    ) -> dict:

        # =================================================
        # 1. Find the selected project
        # =================================================

        selected_project = None

        if plan.project:

            for project in candidate.projects:

                if project.name == plan.project:
                    selected_project = project
                    break

        # =================================================
        # 2. Build project context
        # =================================================

        project_context = None

        if selected_project:

            project_context = {
                "name": selected_project.name,
                "description": selected_project.description,
                "technologies": selected_project.technologies,
            }

            # Preserve resume claims exactly.
            if hasattr(
                selected_project,
                "candidate_claims",
            ):

                project_context[
                    "candidate_claims"
                ] = selected_project.candidate_claims

        # =================================================
        # 3. Extract RAG knowledge
        # =================================================

        knowledge = []

        for result in retrieval_result.get(
            "results",
            [],
        ):

            metadata = result.get(
                "metadata",
                {},
            )

            knowledge.append(
                {
                    "text": result.get(
                        "text",
                        "",
                    ),

                    "page": metadata.get(
                        "page_number"
                    ),

                    "chunk": metadata.get(
                        "chunk_index"
                    ),

                    "distance": result.get(
                        "distance"
                    ),
                }
            )

        # =================================================
        # 4. Build candidate context
        # =================================================

        candidate_context = {
            "name": candidate.name,

            "target_role": candidate.target_role,

            "technical_skills": (
                candidate.technical_skills
            ),

            "professional_skills": (
                candidate.professional_skills
            ),
        }

        # =================================================
        # 5. Build question plan
        # =================================================

        question_plan = {
            "topic": plan.topic,

            "skill": plan.skill,

            "project": plan.project,

            "question_type": (
                plan.question_type
            ),

            "difficulty": plan.difficulty,
        }

        # =================================================
        # 6. Build final context
        # =================================================

        context = {
            "candidate": candidate_context,

            "question_plan": question_plan,

            "project": project_context,

            "retrieved_knowledge": knowledge,
        }

        return context