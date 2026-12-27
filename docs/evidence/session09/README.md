# Session 9: the container, checked again

*Run by Claude Code on 27 December 2026 on this laptop: Docker 29.10.1, Docker Desktop 4.102.0. The code is `main` at
`44710c3` plus the `.dockerignore` line below. Carlos ran the first checkpoint himself on 15 December.*

It ran as a separate copy, with its own name, port and empty volume, so the everyday container and its data were not
touched. The key was made up for the check, and no address or key of the Make automations was given to it.

| Check | 15 December | 27 December |
|---|---|---|
| Image size, limit 250 MB | 206 MB | 210 MB |
| User inside the container | `appuser` | `appuser` |
| `/login` answers | 200 | 200 |
| Data survives `down` and `up -d` | Yes, action 9 | Yes: the same 8 actions, 10,068 orders and 1 failed sign-in made just before |
| Ruff inside the container | Clean | Clean |
| Tests inside the container | 158 pass | 443 pass (366 + 77, in two parts) |
| Bandit inside the container (`-ll`) | 0 High, 9 Medium | 0 High, 0 Medium |

Output: [`container-checks-2026-12-27.txt`](container-checks-2026-12-27.txt). The 15 December figures come from the
to-do list (items 80 and 81); their output was not saved.

**Found and fixed.** `.dockerignore` did not list `local-ca1`, a private folder that Git ignores. An image built on this
laptop would have included it. No image already on the laptop had it, and a server that clones the repository never gets the
folder. After the fix it is not in the image, and neither is `.env` or any database file.

**Not checked:** HTTPS and the production file (`docker-compose.prod.yml`), last rehearsed on 20 December
([`deployment.md`](../../deployment.md)).
