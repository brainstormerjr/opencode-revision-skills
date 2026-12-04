# Agent install

Use this file when the user says something like:

> Install this skill: https://github.com/brainstormerjr/opencode-revision-skills

## Rules

- **Do not use `sudo`.**
- **Do not install Homebrew.**
- **Do not install system packages.**
- The skill is just two folders. Cloning and symlinking is the whole install.
- PDF generation is optional. If WeasyPrint/Poppler are missing, use **HTML-only mode**.
  The user can read the HTML and print it from a browser.
- Do not block the install because optional PDF tools are missing.

## Steps

### 1. Choose a user-owned install directory

```bash
mkdir -p "$HOME/Git/Personal"
```

The examples below use:

```text
$HOME/Git/Personal/opencode-revision-skills
```

### 2. Download the repo

If `git` exists:

```bash
git clone --depth 1 https://github.com/brainstormerjr/opencode-revision-skills.git \
  "$HOME/Git/Personal/opencode-revision-skills"
```

If `git` is missing, use the tarball:

```bash
mkdir -p "$HOME/Git/Personal/opencode-revision-skills"
curl -L https://github.com/brainstormerjr/opencode-revision-skills/archive/refs/heads/main.tar.gz \
  | tar -xz --strip-components=1 -C "$HOME/Git/Personal/opencode-revision-skills"
```

No `sudo` is needed for either path.

### 3. Link the skills into OpenCode

```bash
cd "$HOME/Git/Personal/opencode-revision-skills"
./install.sh
```

This creates:

```text
~/.config/opencode/skills/revision-notes
~/.config/opencode/skills/revision-tutor
```

Existing real folders at those paths are backed up, not deleted.

### 4. Check Python

```bash
python3 --version
```

The skill needs Python 3.9 or newer to build the HTML pack. If `python3` is missing, ask the user to
install it from <https://www.python.org/downloads/> — the macOS installer does not need `sudo`.

### 5. Optional: enable PDF math

Math is rendered to MathJax SVG. If Node is available, install the small Node renderer:

```bash
cd "$HOME/Git/Personal/opencode-revision-skills/skills/revision-notes/scripts/math"
npm install
```

No `sudo`. If Node is missing, math still renders in the HTML via the bundled MathJax; use
`--html-only` for math-heavy packs, or print the HTML from the browser.

### 6. Check optional PDF tools

```bash
cd "$HOME/Git/Personal/opencode-revision-skills/skills/revision-notes"
python3 scripts/doctor.py
```

`doctor.py` exits successfully when only the optional PDF tools are missing. That is expected.

If WeasyPrint/Poppler are missing, **do not install them**. Use HTML-only mode:

```bash
python3 scripts/build.py --dir <pack> --html-only
```

Then tell the user:

> The notes are ready as HTML. Open `notes.html` (overview) and `deep-dive.html` (full explanations)
> in a browser. Use the browser's Print → Save as PDF if you want a PDF.

### 7. Finish

Tell the user to restart OpenCode or reload the session. Then they can say:

> Make revision notes for <course/topic>.

## What not to do

- Do not run `brew install`.
- Do not run `sudo apt install`.
- Do not `pip install weasyprint` into the system Python.
- Do not make PDF output a condition of a successful install.
