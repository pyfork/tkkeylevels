# Brief: repo bootstrap

## Who it's for
Anyone setting the project up on a new machine: a developer, or the server.

## The problem
There is no install command yet. The runtime record
(`.github/guard-data/runtime.txt`) names `scripts/install.sh` as the one
install command, but the file does not exist, so a machine with the wrong
language version is only found out later, by a confusing failure.

## End goal
What a user can see once the feature is done:

1. On a machine with the recorded runtime, `bash scripts/install.sh` from
   the repository root ends with exit code 0 and one line saying so.
2. On a machine with any other version of the runtime, or none, the same
   command stops with exit code 1 and one line naming the version it needs
   and the version it found.

## Out of scope
- Installing packages: safe because the project has no dependency yet;
  revisit when the first dependency lock file is added.
- Installing the runtime itself: safe because the server already has it
  and the script says so when it is missing; revisit when a second machine
  image is used.
- Any product behaviour: safe because this feature only prepares a
  machine; revisit when the first product feature's brief is opened as a
  PR.

## Limits it must respect
None. No budget applies: the script reads one file and runs one command.

## Anything to match
None.

## Rough slice list
One slice, routine, so there is no riskier one to put first.

1. The install command checks the runtime

## Open questions
None.

## Shape

### Entities and invariants
| Entity | Invariants (what must always be true) |
|---|---|
| The runtime record | The only place the wanted version is written; the script reads it and never holds its own copy |
| `scripts/install.sh` | Changes nothing on the machine in this feature; exit code 0 only when the runtime matches |

### API sketch
One command, run by anyone from the repository root:
`bash scripts/install.sh`. No arguments. Output: one line; exit code 0 or 1.

### States
None.

### Expected load
| What | Number | Where the number came from | Budget it touches |
|---|---|---|---|
| Runs | A few a day at most | One run per machine set-up or deploy | None |

### Trust boundaries crossed
None. The script reads a file in the repository and asks the local
`python3` for its version; nothing leaves the machine.

### Key choices
| The choice | The option not taken | Why |
|---|---|---|
| Read the wanted version from the runtime record | Write the version in the script | Two copies would drift apart |
| Match major.minor only | Match the full version | The record holds major.minor; patch releases are safe to take |

### Risky slices
None. The one slice changes no stored data, no access and nothing another
feature relies on yet.

### Shared standards still missing
None.
