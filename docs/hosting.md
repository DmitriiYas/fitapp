# Hosting

Checked 2026-10-11.

## What the course says

Nothing specific. The Handbook (rev2) names GitHub as the integration server and leaves
deployment to the team. The proposal asks for "a small cloud server" under resource
requirements. So the first version runs locally, and the app is kept host-agnostic: all settings
come from environment variables, so moving it to a host is configuration, not code.

## Options for the first deploy

| Option | Cost to us | Fits the pilot? | Catch |
|---|---|---|---|
| **Azure for Students** (recommended) | $100 credit per year, renewable; student email, no card | Yes: App Service runs the app with HTTPS, managed PostgreSQL available | One member owns the subscription; services stop when the credit runs out |
| Heroku via GitHub Student Developer Pack | $13 per month credit for 24 months | Yes: covers a small dyno and Postgres | Needs a card on file; Eco dynos sleep when idle |
| Render free web service + Neon free Postgres | Free, no student verification | Weak: the app sleeps after 15 minutes idle and takes 30+ seconds to wake | Free limits suspend the database until next month if exceeded |
| DigitalOcean via Student Pack | Reportedly withdrawn in August 2026 | n/a | Check the pack page before relying on it |

The pilot needs a public HTTPS address, because phones install the web app and receive push
notifications only over HTTPS.

## Recommendation

Develop and demo locally until the pilot gets close, then deploy to **Azure for Students**. It is
an education offer, needs no credit card, and cannot produce a surprise bill. Render plus Neon is
the fallback if nobody on the team can activate Azure.

## Sources

- GitHub Student Developer Pack: https://education.github.com/pack
- Pack guide (Azure and Heroku offers): https://beingbeginner.com/github-student-developer-pack-guide-2026/
- DigitalOcean change: https://aistudentdiscount.com/digitalocean-github-student-developer-pack-credits/
- Free Postgres tiers: https://www.koyeb.com/blog/top-postgresql-database-free-tiers-in-2026

Offers change often. Confirm on the provider's own page before signing up.
