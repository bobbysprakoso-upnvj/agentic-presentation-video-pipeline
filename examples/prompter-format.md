# Prompter format (grammar only)

This file documents the structure of the input text. It intentionally contains **no example manuscript and no slide content**. Write your own text in your own language.

## Grammar

```
## Slide <number> — <title> (<minutes>:<seconds>)
<your paragraph for this slide>
---
```

- `<number>` starts at 1 and increases by one. The parser expects contiguous numbers.
- `<title>` is any single-line text without line breaks.
- `(<minutes>:<seconds>)` is the intended time budget for the slide.
- The paragraph after the heading is the text sent to TTS. Markdown emphasis markers are stripped.
- `---` ends the slide block. Text after it is ignored until the next heading.

## What an agent should validate

1. Number of headings equals the number of slide images.
2. Slide numbers are contiguous.
3. Every slide has non-empty text.
4. The time budget is a positive value.

## What this repository does not provide

No sample sentences, no sample manuscript, no sample prompter file. Supply your own.
