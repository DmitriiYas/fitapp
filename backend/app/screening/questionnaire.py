"""Health questionnaire: yes/no questions asked once at sign-up, based on PAR-Q+.

Any "yes" flags the user: the app suggests seeing a doctor, keeps weights conservative and hides
supplement advice. The question texts live in a data file so they change without a release.
"""
import dataclasses
import functools
import json
import pathlib

QUESTIONS_FILE = pathlib.Path(__file__).resolve().parent / 'data' / 'health_questions.json'

# Supplement advice is for adults only (revised proposal, F6).
SUPPLEMENT_ADVICE_MIN_AGE = 18


@dataclasses.dataclass(frozen=True)
class Question:
    """One yes/no screening question."""

    id: str
    text: str


@dataclasses.dataclass(frozen=True)
class Questionnaire:
    """The questions and the advice shown when an answer flags a risk."""

    questions: tuple[Question, ...]
    doctor_advice: str


@dataclasses.dataclass(frozen=True)
class Screening:
    """Result of one completed questionnaire."""

    flagged: bool

    @property
    def conservative_weights(self) -> bool:
        """Whether the planner must keep this user's weights conservative."""
        return self.flagged


def parse(content: dict) -> Questionnaire:
    """Build the questionnaire; refused with ValueError if it has no questions or a duplicate id."""
    questions = tuple(Question(id=entry['id'], text=entry['text'])
                      for entry in content['questions'])
    if not questions:
        raise ValueError('the questionnaire has no questions')
    ids = [question.id for question in questions]
    duplicates = sorted({question_id for question_id in ids if ids.count(question_id) > 1})
    if duplicates:
        raise ValueError(f'duplicate question ids {duplicates}')
    return Questionnaire(questions=questions, doctor_advice=content['doctor_advice'])


@functools.cache
def load() -> Questionnaire:
    """The questionnaire from the bundled data file, read once per process."""
    return parse(json.loads(QUESTIONS_FILE.read_text(encoding='utf-8')))


def assess(questionnaire: Questionnaire, answers: dict[str, bool]) -> Screening:
    """Screen one set of answers; every question must be answered once, and nothing else."""
    expected = {question.id for question in questionnaire.questions}
    missing = sorted(expected - answers.keys())
    unknown = sorted(answers.keys() - expected)
    if missing or unknown:
        raise ValueError(f'missing answers {missing}, unknown answers {unknown}')
    return Screening(flagged=any(answers.values()))


def shows_supplement_advice(age: int, screening: Screening) -> bool:
    """Whether this user may see supplement advice: adults whose screening flagged nothing."""
    return age >= SUPPLEMENT_ADVICE_MIN_AGE and not screening.flagged
