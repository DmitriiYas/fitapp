"""Health questionnaire: a "yes" flags the user, and flagged users or minors get no supplements."""
import pytest

from app.screening import questionnaire

ADULT_AGE = questionnaire.SUPPLEMENT_ADVICE_MIN_AGE
CONTENT = {'doctor_advice': 'See a doctor.',
           'questions': [{'id': 'a', 'text': 'A?'}, {'id': 'b', 'text': 'B?'}]}


def answers(value: bool) -> dict[str, bool]:
    return {question.id: value for question in questionnaire.load().questions}


def test_bundled_questionnaire_has_the_seven_par_q_questions():
    loaded = questionnaire.load()
    assert len(loaded.questions) == 7
    assert loaded.doctor_advice


def test_all_no_is_not_flagged():
    screening = questionnaire.assess(questionnaire.load(), answers(False))
    assert not screening.flagged
    assert not screening.conservative_weights


def test_one_yes_flags_the_user_and_keeps_weights_conservative():
    loaded = questionnaire.load()
    one_yes = {**answers(False), loaded.questions[-1].id: True}
    screening = questionnaire.assess(loaded, one_yes)
    assert screening.flagged
    assert screening.conservative_weights


def test_missing_answer_is_refused():
    loaded = questionnaire.parse(CONTENT)
    with pytest.raises(ValueError, match='missing answers'):
        questionnaire.assess(loaded, {'a': False})


def test_unknown_answer_is_refused():
    loaded = questionnaire.parse(CONTENT)
    with pytest.raises(ValueError, match='unknown answers'):
        questionnaire.assess(loaded, {'a': False, 'b': False, 'c': False})


def test_duplicate_question_id_is_refused():
    with pytest.raises(ValueError, match='duplicate'):
        questionnaire.parse({**CONTENT, 'questions': CONTENT['questions'] * 2})


def test_empty_questionnaire_is_refused():
    with pytest.raises(ValueError, match='no questions'):
        questionnaire.parse({**CONTENT, 'questions': []})


@pytest.mark.parametrize(('age', 'flagged', 'shown'), [
    (ADULT_AGE, False, True),
    (ADULT_AGE - 1, False, False),
    (ADULT_AGE, True, False),
    (ADULT_AGE - 1, True, False),
])
def test_supplement_advice_only_for_unflagged_adults(age, flagged, shown):
    screening = questionnaire.Screening(flagged=flagged)
    assert questionnaire.shows_supplement_advice(age, screening) is shown
