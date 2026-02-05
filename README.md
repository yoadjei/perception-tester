# human perception tester

a python app for testing how visual settings affect perception and motor performance. built for an hci course assignment.

## what it does

two tasks:
1. identification: look at an ambiguous cube and pick which way it faces
2. target hitting: click a start button then hit a target as fast as you can

three visual controls:
- contrast (high, medium, low): changes text visibility
- size (small, medium, large): changes font and shape scaling  
- brightness (0 to 100): changes background shade

all trials log to csv with timing, ease ratings, and visual conditions.

## files

- main.py: entry point
- ui_layout.py: window layout with left panel and tabs
- visual_controls.py: theme calculations
- tasks_identification.py: cube identification task
- tasks_target.py: target clicking task
- trial_plan.py: defines trial sequences
- logger_csv.py: handles csv output
- session_state.py: tracks session data

## how to run

```
cd human_tester
python main.py
```

enter a participant id, click start session, then run trials in either tab.

## output

results saved to `results/results.csv` with columns for time, ease rating, and visual conditions.

## requirements

python 3 with tkinter (included by default on most systems)
