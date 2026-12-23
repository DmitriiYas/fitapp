# Class diagram

The backend's logic as a UML class diagram, for
[KAN-93](https://fitappproject.atlassian.net/browse/KAN-93): the services the API calls
(`app/accounts.py`, `app/schedule.py`, `app/workouts.py`) and the planner classes they use
(`app/planner`). The tables they read and write are in the [ER diagram](../er-diagram.md).

`class-diagram.drawio` is the source; open it at <https://app.diagrams.net> and export it again as
`class-diagram.png` after a change.

![Class diagram of the backend services and planner](class-diagram.png)

`Character` and `MuscleStatus` come with the character and muscle-volume work (KAN-58, KAN-44).
