# NetIris

NetIris is a student-led, non-commercial cybersecurity awareness project focused
on Africa. It combines plain-language safety guidance with a static dashboard
of aggregated public threat-intelligence data.

**Release status:** R2 preparation. The project is still under active
development; see [known limitations](#current-limitations) before relying on
the data.

## What the site provides

- **Guides:** practical advice about phishing and other online risks, written
  for students, small businesses, teachers, and everyday users.
- **Threat dashboard:** 90-day aggregate totals, category and country charts,
  region/category/time filters, and a country-centroid map for configured
  locations.
- **Source and privacy information:** notes on data providers, processing, and
  the limits of public threat feeds.

The site is static: the dashboard reads generated JSON files and does not
provide a live API or publish raw indicators.

## How the dashboard works

The scheduled GitHub Actions workflow runs the data pipeline and deploys the
MkDocs site. The data flow is:

1. **Fetch:** collect CISA Known Exploited Vulnerabilities (CISA KEV) records
   and recent IP-bearing records from MalwareBazaar. CISA entries describe
   vulnerabilities and have global, not country-specific, locations.
2. **Normalize:** map source fields to a shared event schema, normalize
   categories and timestamps, reject invalid indicators, and remove duplicate
   events.
3. **Geolocate:** look up public IP indicators using the checked-in DB-IP
   country database. Private, reserved, unresolved, and non-IP indicators do
   not receive a country location.
4. **Aggregate:** group event counts by date, country, continent, category, and
   source, then retain a rolling 90-day history.
5. **Publish:** generate `docs/data/public/cube.json` and
   `docs/data/public/summary.json`. The public cube contains aggregate fields
   only; exact counts below the configured privacy threshold are suppressed.
6. **Render:** the dashboard JavaScript loads those JSON files, applies the
   selected filters, and renders charts and country-centroid bubbles. A marker
   represents an aggregate, not an individual IP or an attacker's precise
   location.

The map includes centroids for configured African countries and selected major global
countries. Global CISA records and country codes without a configured centroid
can appear in summaries or charts but are not plotted on the map.

## Run locally

Use Python 3 and the dependencies in [`requirements.txt`](requirements.txt).
From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `ABUSECH_AUTH_KEY` in `.env` if you want the pipeline to query
MalwareBazaar. Keep credentials local; never commit `.env`.

Run the pipeline and preview the site:

```powershell
python .\src\pipeline.py
mkdocs serve
```

To build the static site without starting a server:

```powershell
mkdocs build --strict
python -m unittest discover -s tests -v
```

The GitHub Actions deployment workflow runs on pushes to `main`, manual
dispatch, and every six hours. It requires the `ABUSECH_AUTH_KEY` repository
secret for authenticated MalwareBazaar requests. Pipeline failures stop that
deployment rather than publishing an empty replacement snapshot.

## Read more

- [Visit the NetIris website](https://boaz205-lab.github.io/netiris/)
- [Open the threat dashboard](https://boaz205-lab.github.io/netiris/dashboard/)
- [Read the phishing guide](https://boaz205-lab.github.io/netiris/wiki/phishing/)
- [Explore data sources](https://boaz205-lab.github.io/netiris/data_sources/)
- [Read about NetIris](https://boaz205-lab.github.io/netiris/about/)
- [Read the privacy policy](https://boaz205-lab.github.io/netiris/privacy/)
- [Contributing guidelines](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Content license](CONTENT_LICENSE.md)
