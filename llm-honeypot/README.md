# LLM-enhanced honeypot: a decoy engineering wiki

A deception environment that poses as the internal documentation wiki of a fictional company, StratosDev. It is meant for observing an intruder who is already inside a network and is looking for credentials and ways to move further. Every request is logged for later analysis.

Everything in the decoy is invented: the company, the people, the IP addresses, and every password, key and token under `app/static/` and in the wiki pages. None of them work anywhere.

## How it works

- **Decoy app:** a Flask application in a Docker container (`app/app.py`). The login page accepts any username and password, records them, and lets the visitor into the wiki.
- **Ten artefacts:** five wiki pages whose text was drafted with an LLM from a fixed set of story details and then edited by hand (onboarding guide, incident post-mortem, API docs, architecture notes, meeting minutes), and five hand-written files to download (`.env.staging`, an nginx config, a compose file, a shell history and an auth log).
- **Logging:** each request is appended to `logs/interactions.json`, one JSON object per line.
- **Attacker playbooks:** `run_playbooks.py` replays five scripted behaviours (reconnaissance, credential stuffing, curious insider, credential hunting, fingerprinting) over 15 sessions, so there is data to analyse without real attackers.

`logs/interactions.json` is a sample capture from those playbooks plus some manual browsing. Browser cookies have been removed from it.

## Running it

You need Docker, and Python 3.9 or later with `requests` for the playbook script.

```
docker compose up -d --build
```

The wiki is then at http://localhost. To generate traffic and stop the container afterwards:

```
pip install requests
python run_playbooks.py
docker compose down
```

Run this only on your own machine. It is not hardened and must not be exposed to the internet.

## Limitations

- **Shallow interaction.** There is only an HTTP service. An intruder who looks for SSH, DNS or other hosts finds nothing behind the wiki.
- **Any login works.** Someone who tries obviously wrong credentials will notice the deception at once.
- **Scripted attackers.** The behaviour in the sample log comes from the playbooks, so it says nothing about how real intruders would react to the decoys.
- **Static content.** The LLM was used once to draft pages; the honeypot does not generate responses live.
