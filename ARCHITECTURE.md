# Architecture

To be written once the stack and scope are agreed with the team.

## Parts

- **Screening** (`backend/app/screening/`): the health questionnaire asked once at sign-up
  (questions in `data/health_questions.json`). A "yes" flags the user: conservative weights,
  advice to see a doctor and no supplement advice. It has no web or database code.
