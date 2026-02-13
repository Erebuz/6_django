import datetime

from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape

from polls.models import Choice, Question


def create_question(question_text, days):
    """
    Create a question with the given `question_text` and published the
    given number of `days` offset to now (negative for questions published
    in the past, positive for questions that have yet to be published).
    """
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time)


def create_choice(question, choice_text="Choice", votes=0):
    """
    Create a choice by question with the given `choice_text` and selected "votes" number.
    """
    return Choice.objects.create(
        question=question, choice_text=choice_text, votes=votes
    )


class QuestionModelTests(TestCase):
    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is in the future.
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is older than 1 day.
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        """
        was_published_recently() returns True for questions whose pub_date
        is within the last day.
        """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)


class QuestionIndexViewTests(TestCase):
    def test_no_questions(self):
        """
        If no questions exist, an appropriate message is displayed.
        """
        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_past_question(self):
        """
        Questions with a pub_date in the past are displayed on the
        index page.
        """
        question = create_question(question_text="Past question.", days=-30)
        create_choice(question)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question],
        )

    def test_future_question(self):
        """
        Questions with a pub_date in the future aren't displayed on
        the index page.
        """
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_future_question_and_past_question(self):
        """
        Even if both past and future questions exist, only past questions
        are displayed.
        """
        question = create_question(question_text="Past question.", days=-30)
        question_future = create_question(question_text="Future question.", days=30)
        create_choice(question)
        create_choice(question_future)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question],
        )

    def test_two_past_questions(self):
        """
        The questions index page may display multiple questions.
        """
        question1 = create_question(question_text="Past question 1.", days=-30)
        create_choice(question1)
        question2 = create_question(question_text="Past question 2.", days=-5)
        create_choice(question2)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question2, question1],
        )

    def test_with_choice_questions(self):
        """
        The questions with choice displayed
        """
        question = create_question(question_text="Question.", days=-1)
        create_choice(question=question)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [question])

    def test_with_no_choice_questions(self):
        """
        The questions with choice displayed
        """
        question = create_question(question_text="Question.", days=1)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [])


class QuestionDetailViewTests(TestCase):
    def test_future_question(self):
        """
        The detail view of a question with a pub_date in the future
        returns a 404 not found.
        """
        future_question = create_question(question_text="Future question.", days=5)
        url = reverse("polls:detail", args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        """
        The detail view of a question with a pub_date in the past
        displays the question's text.
        """
        past_question = create_question(question_text="Past Question.", days=-5)
        create_choice(past_question)
        url = reverse("polls:detail", args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)


class QuestionResultsViewTests(TestCase):
    def test_future_question(self):
        """
        The detail view of a question with a pub_date in the future
        returns a 404 not found.
        """
        future_question = create_question(question_text="Future question.", days=5)
        url = reverse("polls:results", args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        """
        The detail view of a question with a pub_date in the past
        displays the question's text.
        """
        past_question = create_question(question_text="Past Question.", days=-5)
        create_choice(past_question)
        url = reverse("polls:results", args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)


class QuestionModelFieldTests(TestCase):
    def test_question_text_max_length(self):
        """Test that question_text max_length is 200 characters."""
        question = Question(question_text="a" * 200, pub_date=timezone.now())
        question.full_clean()

    def test_question_text_too_long(self):
        """Test that question_text longer than 200 chars raises ValidationError."""
        question = Question(question_text="a" * 201, pub_date=timezone.now())
        with self.assertRaises(ValidationError):
            question.full_clean()

    def test_choice_text_max_length(self):
        """Test that choice_text max_length is 200 characters."""
        question = create_question(question_text="Test", days=0)
        choice = Choice(question=question, choice_text="a" * 200)
        choice.full_clean()

    def test_choice_text_too_long(self):
        """Test that choice_text longer than 200 chars raises ValidationError."""
        question = create_question(question_text="Test", days=0)
        choice = Choice(question=question, choice_text="a" * 201)
        with self.assertRaises(ValidationError):
            choice.full_clean()


class QuestionModelRelationshipTests(TestCase):
    def test_question_choice_relationship(self):
        """Test that choices are correctly related to questions."""
        question = create_question(question_text="Test question", days=0)
        choice = create_choice(question=question, choice_text="Test choice")

        self.assertEqual(choice.question, question)
        self.assertIn(choice, question.choice_set.all())

    def test_cascade_delete(self):
        """Test that choices are deleted when their question is deleted."""
        question = create_question(question_text="Test question", days=0)
        choice = create_choice(question=question, choice_text="Test choice")

        question_id = question.id
        question.delete()

        self.assertFalse(Question.objects.filter(id=question_id).exists())
        self.assertFalse(Choice.objects.filter(id=choice.id).exists())


class QuestionPaginationTests(TestCase):
    def test_pagination_is_five(self):
        """Test that only 5 most recent questions are displayed."""
        # Создаем 10 вопросов
        for i in range(10):
            question = create_question(question_text=f"Question {i}", days=-i)
            create_choice(question=question)

        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context["latest_question_list"]), 5)

        expected_questions = Question.objects.order_by("-pub_date")[:5]
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [q.question_text for q in expected_questions],
            transform=lambda x: x.question_text,
        )


class VoteViewTests(TestCase):
    def test_vote_for_choice(self):
        """
        Voting for a choice should increase its vote count by 1.
        """
        question = create_question(question_text="Test question", days=-1)
        choice = create_choice(question=question, choice_text="Test choice", votes=0)

        url = reverse("polls:vote", args=(question.id,))
        response = self.client.post(url, {"choice": choice.id})

        # Check that the vote count was incremented
        choice.refresh_from_db()
        self.assertEqual(choice.votes, 1)
        # Check that we got redirected to the results page
        self.assertRedirects(response, reverse("polls:results", args=(question.id,)))

    def test_vote_without_choice(self):
        """
        Voting without selecting a choice should redisplay the form with an error.
        """
        question = create_question(question_text="Test question", days=-1)
        create_choice(question=question, choice_text="Test choice")

        url = reverse("polls:vote", args=(question.id,))
        response = self.client.post(url, {})  # No choice selected
        expected_error = escape("You didn't select a choice.")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, expected_error)
        self.assertTemplateUsed(response, "polls/detail.html")

    def test_vote_nonexistent_choice(self):
        """
        Voting for a non-existent choice should return a 404.
        """
        question = create_question(question_text="Test question", days=-1)
        create_choice(question=question, choice_text="Test choice")

        url = reverse("polls:vote", args=(question.id,))
        response = self.client.post(url, {"choice": 999})  # Non-existent choice ID

        expected_error = escape("You didn't select a choice.")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, expected_error)
        self.assertTemplateUsed(response, "polls/detail.html")

    def test_vote_updates_vote_count_correctly(self):
        """
        Multiple votes should be counted correctly.
        """
        question = create_question(question_text="Test question", days=-1)
        choice1 = create_choice(question=question, choice_text="Choice 1", votes=0)
        choice2 = create_choice(question=question, choice_text="Choice 2", votes=0)

        url = reverse("polls:vote", args=(question.id,))

        # Vote for choice1 twice and choice2 once
        self.client.post(url, {"choice": choice1.id})
        self.client.post(url, {"choice": choice1.id})
        self.client.post(url, {"choice": choice2.id})

        # Refresh objects from database
        choice1.refresh_from_db()
        choice2.refresh_from_db()

        self.assertEqual(choice1.votes, 2)
        self.assertEqual(choice2.votes, 1)


class QuestionResultsViewAdditionalTests(TestCase):
    def test_results_view_uses_correct_template(self):
        """Test that the results view uses the correct template."""
        question = create_question(question_text="Test question", days=-1)
        create_choice(question=question)

        response = self.client.get(reverse("polls:results", args=(question.id,)))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "polls/results.html")

    def test_results_view_shows_correct_vote_counts(self):
        """Test that the results view shows correct vote counts."""
        question = create_question(question_text="Test question", days=-1)
        choice1 = create_choice(question=question, choice_text="Choice 1", votes=3)
        choice2 = create_choice(question=question, choice_text="Choice 2", votes=5)

        response = self.client.get(reverse("polls:results", args=(question.id,)))

        self.assertContains(response, f"{choice1.choice_text} -- {choice1.votes} vote")
        self.assertContains(response, f"{choice2.choice_text} -- {choice2.votes} votes")


class QuestionDetailViewAdditionalTests(TestCase):
    def test_detail_view_uses_correct_template(self):
        """Test that the detail view uses the correct template."""
        question = create_question(question_text="Test question", days=-1)
        create_choice(question=question)

        response = self.client.get(reverse("polls:detail", args=(question.id,)))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "polls/detail.html")

    def test_detail_view_shows_question_choices(self):
        """Test that the detail view shows all choices for a question."""
        question = create_question(question_text="Test question", days=-1)
        choice1 = create_choice(question=question, choice_text="Choice 1")
        choice2 = create_choice(question=question, choice_text="Choice 2")

        response = self.client.get(reverse("polls:detail", args=(question.id,)))

        self.assertContains(response, choice1.choice_text)
        self.assertContains(response, choice2.choice_text)

        self.assertContains(response, "<form")
        self.assertContains(response, 'type="radio"')
        self.assertContains(response, 'type="submit"')
