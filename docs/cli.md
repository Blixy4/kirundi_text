# Command line

```text
kirundi-text <command> [options]
python -m kirundi_text <command> [options]
```

## Install

```bash
pipx install kirundi_text        # recommended
```

On Debian, Ubuntu and Linux Mint, `pip install` outside a virtual environment can fail with `externally-managed-environment`.
`pipx` avoids that. Without pipx:

```bash
python3 -m venv ~/.venvs/kirundi && ~/.venvs/kirundi/bin/pip install kirundi_text
```

Avoid `--break-system-packages`.

## Commands

| Command | What it does | Example | Output |
|---|---|---|---|
| `num N [--class C]` | digits to words | `kirundi-text num 3 --class 2` | `batatu` |
| `num D.D` | decimals | `kirundi-text num 45.4` | `mirongo ine na gatanu n'ibice bine` |
| `num A/B` | fractions | `kirundi-text num -4/5` | `haze bine vya gatanu` |
| `ordinal N` or `ordinal WORDS` | first, second, third | `kirundi-text ordinal 3` | `ica gatatu` |
| `words TEXT` | words to digits | `kirundi-text words mirongo ibiri na rimwe` | `21` |
| `interactive` | type numbers or words in a loop | `kirundi-text interactive` | prompt, `q` to quit |
| `money N` | francs in words | `kirundi-text money 2` | `amafaranga abiri` |
| `date [YYYY-MM-DD] [--short] [--itariki]` | format a date, today by default | `kirundi-text date 2026-12-03` | `Kuwa kane, 3 Kigarama 2026` |
| `month VALUE` | month name from number, or number from name | `kirundi-text month 12` | `Kigarama` |
| `norm TEXT` | normalize | `kirundi-text norm "n’amajana  abiri"` | `n'amajana abiri` |
| `fold TEXT` | search key | `kirundi-text fold Éducation` | `education` |
| `tokens TEXT` | one token per line | `kirundi-text tokens "n'amajana"` | `n'` and `amajana` |
| `expand TEXT` | digits in text to words | `kirundi-text expand Nafashe 3 abantu` | `Nafashe gatatu abantu` |

## Exit codes

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | invalid value (out of range, bad date, text that is not a number) |
| 2 | usage error (unknown command, missing argument, no command) |

Errors go to standard error as `error: ...`, results to standard output, so the output is safe to pipe.
