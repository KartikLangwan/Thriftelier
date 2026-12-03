# Fixer prompt

Same fixed part as `worker-builder.md` (copy it unchanged up to and including the reply format, so the cached prefix is reused), then replace the task block with:

```
Fix list for {{file}} (you own only this file{{and_others}}):
1. [{{severity}}] {{rule}} at {{location}}: {{fix}}
2. ...
Fix each item with the smallest change. Do not refactor or restyle anything else.
Reply format as above, with task id FIX-{{n}}.
```
