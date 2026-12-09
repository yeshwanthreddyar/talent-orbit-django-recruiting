# Talent Orbit — AI-assisted recruitment workspace

A standalone Django portfolio project with a private hiring pipeline, local NLP evidence extraction, an optional Ollama draft studio, and an original animated 3D-style illustration. Employers remain responsible for every decision. The app never recommends, rates, ranks, or rejects an applicant.

## Run on Windows

Use Python 3.10+ (tested on Python 3.12). Extract the ZIP and open PowerShell in the folder containing `manage.py`.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/). The seed command adds fictional demo applicants and an account named `orbit-demo` with password `OrbitDemo-2027!` (new demo account only). Alternatively, use **Create account** for an empty, isolated workspace. Do not use demo credentials outside your local machine.

On macOS/Linux, run the same commands with `python3 -m venv .venv` and `.venv/bin/python` in place of the Windows executable.

## Try the workflow

1. **Roles → Create role**: describe the opening and enter comma-separated skills.
2. Open the role and select **Add applicant**. Paste fictional work/project evidence as plain resume text; PDF upload is not supported.
3. On the applicant page, review the explicit skills and source excerpts. Change the stage yourself or edit/delete the record. Searching by name/role and filtering by stage is available under **Applicants**.
4. In **Draft studio**, select a role and request a job description or interview questions. The result is a draft, never auto-published. Without Ollama, a local template gives a usable starting point.

## Optional Ollama

The app is usable without any model or API key. Install [Ollama](https://ollama.com/) locally, start its default local server on port 11434 (the desktop app may already run it), and pull a model:

```powershell
ollama pull llama3.2:3b
$env:OLLAMA_MODEL = "llama3.2:3b"
.\.venv\Scripts\python.exe manage.py runserver
```

Only the selected **role's title, team, location, description, and skill list** go to the model through the fixed local Ollama endpoint. Don't include confidential personal details in those fields. No applicant names, emails, notes, or resumes go to Ollama. The UI labels output **Local Ollama**, **Offline template**, or **Offline template (Ollama unavailable)**. Slow or failing calls fall back to the template. Always review model drafts for suitability and accuracy.

Resume evidence uses an offline glossary with exact, case-insensitive word boundaries and extracts short source passages containing action verbs. It can miss relevant information or match mentions that do not demonstrate experience. Its obvious private-line filter is limited and not a substitute for reviewing the material before saving it.

## Verify

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

Tests cover workspace isolation, registration, role/applicant creation and editing, manual stage changes, deletion, CSRF, offline drafts and the mocked Ollama contract. The live Ollama model is optional and not needed for tests.

## Project map and privacy

- `workspace/models.py`: database and ownership model; applicants inherit access from their role.
- `workspace/views.py`: authenticated role, applicant and draft workflows.
- `workspace/nlp.py`: deterministic resume evidence and role-only draft adapters.
- `templates/`: server-rendered workflow pages, separate login and registration.
- `static/`: responsive layout, original pseudo-3D artwork and motion with reduced-motion support.

This is a local portfolio demo, not a production hiring system. SQLite data is locally stored **unencrypted at rest**; do not use real resumes in this demo. Records and pasted resume text can be deleted in the workspace. For deployment, configure a permanent secret with `DJANGO_SECRET_KEY`, disable debug (`DJANGO_DEBUG=0`), configure trusted hosts and TLS, and add deployment-appropriate protections such as rate limiting and a retention policy. The intentionally local development default secret is not a production secret. No accounts, databases, virtual environment, or external dependencies' code are packaged.

## Admin and audit logs

Run `python manage.py migrate`, then open `/admin/` on this project's address.
For a fresh database, use `python manage.py createsuperuser` and enter a unique
password at the hidden prompt.

- **Audit logs > Request and sign-in events** shows route patterns, response
  statuses, sign-ins, sign-outs, and failed sign-ins. Actor IDs match user IDs.
- **Administration > Log entries** shows changes made through Django Admin.
- Both views are read-only and restricted to superusers. The audit table does
  not store passwords, raw URLs, query parameters, form data, or uploads.
  Static files, routine admin reads, historical logs, and external service logs
  are not collected. Manage the audit table's retention with your database.

Open `/admin/logs/` for the separate, searchable audit dashboard. It combines
app requests, authentication events, and Django Admin changes in a single
timeline. Sign in with the same active Django superuser account.
