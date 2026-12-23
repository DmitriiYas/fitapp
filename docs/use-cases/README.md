# Use case diagram

The core happy path of the Statement of Work (Confluence, space SD, Sections 3.1 to 3.3) as a UML
use case diagram, for [KAN-90](https://fitappproject.atlassian.net/browse/KAN-90). Use case and
FR numbers are the Statement of Work's.

`use-cases.drawio` is the source; open it at <https://app.diagrams.net> and export it again as
`use-cases.png` after a change.

![Use case diagram of the core happy path](use-cases.png)

| Use case | Actor | FRs | Relation |
|---|---|---|---|
| UC1 Sign up | User | FR-1.1 to FR-1.5 | includes UC2 |
| UC2 Answer health questionnaire | User | FR-1.4 | |
| UC4 View today's workout | User | FR-2.2, FR-2.5 | includes UC9 |
| UC5 Do the workout (log each set) | User | FR-3.1 to FR-3.6 | includes UC8 |
| UC6 Rate a set too easy / too hard | User | FR-4.1 | extends UC5 |
| UC7 Substitute an exercise | User | FR-4.2, FR-4.3 | extends UC5 |
| UC8 Update character stats | System | FR-2.1, FR-5.3 | |
| UC9 Prepare next workout | Scheduler | FR-2.2 to FR-2.4, FR-4.6 | |
| UC11 View character and progress | User | FR-5.1, FR-5.2, FR-5.4 | |
