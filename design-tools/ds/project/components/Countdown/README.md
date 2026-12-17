Time left on a quest, or to the day-end reset.

## States
- **Normal:** muted label, white digits. `6H 12M LEFT`.
- **Warning (under 2 hours):** amber label and digits, with the clock icon. The same moment turns the XP bar amber.
- **Overdue:** red, `OVERDUE 02H 10M`.
- Format: days and hours (`12D 04H`) above 24 hours, hours and minutes (`06H 12M`) under 24 hours, minutes and seconds (`14M 05S`) under 1 hour. Digits are tabular so they don't jump.

## Use
Never colour alone: the clock icon and the word `LEFT` or `OVERDUE` are always present. Update once a second only when under 1 hour; otherwise once a minute. Announce threshold changes (amber and red) once in a polite live region.
