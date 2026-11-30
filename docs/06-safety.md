# Safety and privacy

## Voice and image consent

- Only clone a voice with the speaker's explicit consent. A short sample is still personal data.
- Do not publish a voice sample or presenter photo in the repository. They belong in the operator's private working directory.
- If you generate a video for someone else, confirm that they agree to the synthetic voice before sharing it.

## Secrets

- `HF_TOKEN` stays in the environment. The scripts do not read token files and do not print tokens.
- `.env` is ignored by Git. If a token is ever committed, revoke it immediately; removing the commit is not enough.
- Never paste a token into a manifest, a log, or a chat message.

## Venue rules

Some conferences require disclosure of generative-AI use and expect the author to be present for questions. Check the current rules of the venue you submit to. This repository makes no claim about any specific venue.

## Publication checklist

- No manuscript, prompter text, slides, voice, photo, or rendered media in the repository.
- No real names, paper identifiers, email addresses, or private drive paths.
- Third-party licences attributed in `NOTICE.md`.
- Repository private until the checklist above has been reviewed.
