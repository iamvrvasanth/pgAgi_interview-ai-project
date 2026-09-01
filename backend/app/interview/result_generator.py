from statistics import mean


class InterviewResultGenerator:

    def generate(self, session: dict) -> dict:

        questions = session.get("questions", [])

        if not questions:
            raise ValueError(
                "No completed interview questions found."
            )

        # =====================================================
        # Collect evaluation data
        # =====================================================

        scores = []

        technical_scores = []
        relevance_scores = []
        depth_scores = []
        clarity_scores = []

        strengths = []
        improvement_areas = []

        for record in questions:

            evaluation = record.get(
                "evaluation",
                {}
            )

            # ---------------------------------------------
            # Score
            # ---------------------------------------------

            score = evaluation.get("score")

            if isinstance(score, (int, float)):
                scores.append(score)

            # ---------------------------------------------
            # Category scores
            # ---------------------------------------------

            technical = self._rating_to_score(
                evaluation.get("technical_correctness")
            )

            relevance = self._rating_to_score(
                evaluation.get("relevance")
            )

            depth = self._rating_to_score(
                evaluation.get("depth")
            )

            clarity = self._rating_to_score(
                evaluation.get("clarity")
            )

            if technical is not None:
                technical_scores.append(technical)

            if relevance is not None:
                relevance_scores.append(relevance)

            if depth is not None:
                depth_scores.append(depth)

            if clarity is not None:
                clarity_scores.append(clarity)

            # ---------------------------------------------
            # Strengths
            # ---------------------------------------------

            for item in evaluation.get(
                "strengths",
                []
            ):

                if item and item not in strengths:
                    strengths.append(item)

            # ---------------------------------------------
            # Missing concepts
            # ---------------------------------------------

            for item in evaluation.get(
                "missing_concepts",
                []
            ):

                if (
                    item
                    and item not in improvement_areas
                ):
                    improvement_areas.append(item)

            # ---------------------------------------------
            # Technical issues
            # ---------------------------------------------

            for item in evaluation.get(
                "technical_issues",
                []
            ):

                if (
                    item
                    and item not in improvement_areas
                ):
                    improvement_areas.append(item)

        # =====================================================
        # Calculate averages
        # =====================================================

        average_score = self._average(scores)

        technical_score = self._average(
            technical_scores
        )

        relevance_score = self._average(
            relevance_scores
        )

        depth_score = self._average(
            depth_scores
        )

        clarity_score = self._average(
            clarity_scores
        )

        # =====================================================
        # Overall assessment
        # =====================================================

        overall_assessment = (
            self._get_overall_assessment(
                average_score
            )
        )

        recommendation = (
            self._get_recommendation(
                average_score
            )
        )

        # =====================================================
        # Build report
        # =====================================================

        report = {
            "session_id": session.get(
                "session_id"
            ),

            "target_role": session.get(
                "target_role"
            ),

            "status": session.get(
                "status"
            ),

            "total_questions": session.get(
                "total_questions",
                len(questions)
            ),

            "completed_questions": len(
                questions
            ),

            "average_score": average_score,

            "category_scores": {
                "technical_correctness":
                    technical_score,

                "relevance":
                    relevance_score,

                "depth":
                    depth_score,

                "clarity":
                    clarity_score,
            },

            "overall_assessment":
                overall_assessment,

            "recommendation":
                recommendation,

            "strengths":
                strengths[:10],

            "improvement_areas":
                improvement_areas[:10],

            "question_results":
                self._build_question_results(
                    questions
                ),
        }

        return report

    # =====================================================
    # Rating → numeric score
    # =====================================================

    def _rating_to_score(
        self,
        rating
    ):

        if not rating:
            return None

        rating = str(
            rating
        ).strip().lower()

        mapping = {
            "very weak": 2,
            "weak": 4,
            "moderate": 6,
            "strong": 8,
            "very strong": 10,
        }

        return mapping.get(
            rating
        )

    # =====================================================
    # Average helper
    # =====================================================

    def _average(
        self,
        values
    ):

        if not values:
            return 0

        return round(
            mean(values),
            2
        )

    # =====================================================
    # Overall assessment
    # =====================================================

    def _get_overall_assessment(
        self,
        score
    ):

        if score >= 8.5:
            return "Excellent"

        if score >= 7:
            return "Good"

        if score >= 5:
            return "Moderate"

        if score >= 3:
            return "Needs Improvement"

        return "Weak"

    # =====================================================
    # Recommendation
    # =====================================================

    def _get_recommendation(
        self,
        score
    ):

        if score >= 8:
            return (
                "Strong candidate — "
                "proceed to the next interview round."
            )

        if score >= 6:
            return (
                "Potential candidate — "
                "consider proceeding with further evaluation."
            )

        if score >= 4:
            return (
                "Candidate needs improvement — "
                "consider additional technical screening."
            )

        return (
            "Candidate does not currently demonstrate "
            "sufficient technical depth for the target role."
        )

    # =====================================================
    # Individual question results
    # =====================================================

    def _build_question_results(
        self,
        questions
    ):

        results = []

        for record in questions:

            evaluation = record.get(
                "evaluation",
                {}
            )

            question_data = record.get(
                "question",
                {}
            )

            results.append({

                "question_number":
                    record.get(
                        "question_number"
                    ),

                "question":
                    question_data.get(
                        "question"
                    ),

                "topic":
                    question_data.get(
                        "topic"
                    ),

                "skill":
                    question_data.get(
                        "skill"
                    ),

                "score":
                    evaluation.get(
                        "score",
                        0
                    ),

                "technical_correctness":
                    evaluation.get(
                        "technical_correctness"
                    ),

                "relevance":
                    evaluation.get(
                        "relevance"
                    ),

                "depth":
                    evaluation.get(
                        "depth"
                    ),

                "clarity":
                    evaluation.get(
                        "clarity"
                    ),
            })

        return results