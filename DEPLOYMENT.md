# Commerce risk lab hosting

Use a Hugging Face Docker Space on CPU Basic only. Copy app/SPACE.md as README.md, the Dockerfile, .dockerignore, requirements.txt and required Python modules and CSVs from app into the Space root. Exclude SQLite, keys, virtual environments, tests and local model files. Verify /_stcore/health and then complete the README workflow and download the JSON report. Do not enable paid storage or accelerators.

PUBLIC_DEMO=1 enables fictional input and keeps only the latest 100 events in the current session. No operator password is required in this mode. Private local mode uses DASH_PASSWORD. Public MQTT and training-set uploads are disabled. Restarting clears session data.

The image trains CPU models once from the bundled tables at build time. Only those trusted artifacts are loaded for public inference.

## Data relationships

Session history contains timestamped event dictionaries. In private local mode SQLite stores events(t, data).

## Verification

Local validation passed 3 test methods. See [mobile capture](app/mobile.png). Hosting and database access must be confirmed separately.
