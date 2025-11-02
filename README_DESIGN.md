Design / UI notes

- Global background: `public/photo-2.jpg` is used as the site-wide background. Put your chosen high-resolution image at `public/photo-2.jpg`.
- Font: Sora (imported in `static/css/glassmorphism.css` and `base.html`).
- Hero images: 4 abstract SVGs were added under `static/images/hero1.svg`..`hero4.svg` and `public/hero1.svg`..`hero4.svg`.

DB migration helper

- To add new `first_name`/`last_name` columns to existing DB, run:

    python migrate_add_user_patient_names.py

This script targets the `instance/hospital.db` by default unless you set `DATABASE_URL`.

Troubleshooting

- If the app fails to open the DB, ensure `instance/hospital.db` exists and is writable by your user.
- You can pass a custom DB URI by setting `DATABASE_URL` before running the app.
