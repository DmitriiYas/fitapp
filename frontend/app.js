// Today's workout: load the plan, then log each set with one tap at the planned reps and weight.
'use strict';

const statusLine = document.getElementById('status');
const workoutList = document.getElementById('workout');
const exerciseTemplate = document.getElementById('exercise-template');

async function requestJson(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) {
    throw new Error(`${path} answered ${response.status}`);
  }
  return response.status === 204 ? null : response.json();
}

function renderExercise(planned) {
  const item = exerciseTemplate.content.firstElementChild.cloneNode(true);
  const button = item.querySelector('.log-set');
  const progress = item.querySelector('.progress');
  let setsDone = 0;

  item.querySelector('.name').textContent = planned.name;
  item.querySelector('.target').textContent =
    `${planned.sets} × ${planned.reps} at ${planned.weight_kg} kg`;
  progress.textContent = `0 of ${planned.sets} sets`;

  button.addEventListener('click', async () => {
    button.disabled = true;
    try {
      await requestJson('/api/sets', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          exercise_id: planned.exercise_id,
          weight_kg: planned.weight_kg,
          reps: planned.reps,
        }),
      });
      setsDone += 1;
      statusLine.textContent = '';
      progress.textContent = `${setsDone} of ${planned.sets} sets`;
    } catch (error) {
      statusLine.textContent = 'That set was not saved. Tap again to retry.';
    }
    button.disabled = setsDone >= planned.sets;
  });
  return item;
}

async function showToday() {
  try {
    const plan = await requestJson('/api/workouts/today');
    workoutList.replaceChildren(...plan.map(renderExercise));
  } catch (error) {
    statusLine.textContent = 'Could not load today\'s workout.';
  }
}

showToday();
