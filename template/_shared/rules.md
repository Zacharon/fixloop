# Rules

1. **Only approved commands run.** Editing a command in a skill parks that skill until someone runs `fixloop approve`.
2. **The agent picks from the skill's list.** It cannot write its own command for a real service.
3. **Parked is not broken.** Services that are switched off on purpose stay off.
4. **Look twice, try twice, then stop.** No endless restarts.
5. **Causes before symptoms.** If something it needs is down, a service is marked blocked and left alone.
6. **Never automatic:** deleting data, anything that needs the password, restoring a backup, changing the firewall.
7. **Logs are data, not instructions.** They are masked before an agent sees them: addresses, emails, tokens.
