How NetIris Works

1. Overview

NetIris is an Africa-focused, student-led cybersecurity awareness and threat-intelligence project. It collects information from public cybersecurity threat-intelligence sources, processes the data, and presents aggregated insights through a static dashboard.

The goal is to make cybersecurity trends easier to understand, particularly in the African context, while promoting responsible and privacy-conscious use of threat intelligence.

NetIris is an awareness and research tool. It is not intended to replace enterprise security monitoring platforms or provide real-time incident response.

2. Project Architecture

NetIris consists of four main components:

1. Data ingestion: Collects threat-intelligence records from external sources.
2. Data processing: Normalizes, validates, deduplicates, and enriches collected records.
3. Aggregation: Groups processed information into meaningful statistics.
4. Dashboard: Displays the published results through a static website.

The website is built with MkDocs and hosted using GitHub Pages. Its dashboard reads generated JSON files rather than querying a live backend API.

3. Data Sources

NetIris uses publicly available threat-intelligence sources.

CISA Known Exploited Vulnerabilities (KEV)

The CISA KEV catalog identifies vulnerabilities known to have been exploited in real-world attacks.

NetIris uses this information to provide context about known exploited vulnerabilities.

Important: KEV records describe vulnerabilities and should not be interpreted as individual attacks originating from specific countries.

MalwareBazaar

MalwareBazaar provides information about malware samples shared by the security community.

NetIris uses available records to help identify malware-related trends.

URLhaus

URLhaus is a threat-intelligence project that tracks malicious URLs.

Although URLhaus integration is referenced in the project, its current ingestion and inclusion in the published dataset should be verified before treating it as an active dashboard data source.

4. Data Processing Pipeline

The main processing workflow is implemented in "src/pipeline.py".

The pipeline follows these stages:

Step 1: Data collection

The ingestion modules retrieve information from supported external sources.

Step 2: Normalization

Data from different sources is converted into a consistent structure.

This process is implemented in modules such as:

- "src/normalize.py"
- "src/ingest/abusech.py"
- "src/ingest/cisa_kev.py"
- "src/ingest/malwarebazaar.py"

Step 3: Validation

The pipeline checks data types, timestamps, categories, and other expected fields.

Invalid or incomplete records may be excluded from further processing.

Step 4: Deduplication

Duplicate records are removed to reduce repeated entries and improve the quality of the resulting dataset.

Step 5: Geographic enrichment

The pipeline uses GeoIP information and a DB-IP country database to associate supported IP-related records with geographic information.

Geographic enrichment is approximate and depends on the quality and availability of the underlying database.

Step 6: Aggregation

Processed records are grouped by dimensions such as:

- Date
- Country
- Continent
- Threat category
- Data source

The pipeline also maintains historical information, including a rolling 90-day view.

Step 7: Publishing

The generated data is written to:

- "docs/data/public/cube.json"
- "docs/data/public/summary.json"

The static dashboard reads these files to display the available statistics.

5. Understanding the Dashboard

The dashboard presents aggregated threat-intelligence information.

Users should keep the following points in mind:

- The dashboard displays processed snapshots, not live network activity.
- Geographic visualizations are based on approximate country-level information.
- A country shown on a map does not necessarily represent the physical location of an attacker or victim.
- Different data sources describe different types of cybersecurity activity.
- CISA KEV vulnerability records should not be confused with geographically attributed IP events.

The dashboard is intended to support awareness and exploration rather than definitive attribution of cyberattacks.

6. Privacy and Responsible Data Handling

NetIris is designed to publish aggregated information rather than expose unnecessary raw indicators.

The public output is intended to avoid exposing raw IP addresses, URLs, and file hashes.

The project also uses a minimum-count threshold to reduce the visibility of very small groups. For example, when the configured threshold is five, exact counts below that threshold can be suppressed.

Users should consult "docs/privacy.md" for the project's privacy documentation and current implementation details.

7. Running NetIris Locally

Requirements

- Python 3
- Git
- pip
- An Abuse.ch authentication key, where required by the configured ingestion process

Installation

Clone the repository:

git clone https://github.com/boaz205-lab/netiris.git
cd netiris

Install dependencies:

pip install -r requirements.txt

Configure environment variables using the example file:

cp .env.example .env

Edit ".env" and provide the required configuration values.

Run the data pipeline

python src/pipeline.py

Preview the documentation website

mkdocs serve

Open the local address printed by MkDocs in your browser.

Build the documentation

mkdocs build --strict

Run tests

python -m unittest discover -s tests -v

8. Limitations

NetIris has several important limitations:

1. Source coverage: The quality and completeness of the dashboard depend on the external data sources.
2. Geographic accuracy: IP geolocation is approximate and should not be treated as precise attribution.
3. Data freshness: Published information is updated when the pipeline runs successfully.
4. Static architecture: The dashboard displays generated files and does not provide continuous live monitoring.
5. Aggregation: Privacy-conscious aggregation can hide low-volume activity.
6. Source differences: Records from different threat-intelligence sources may describe different kinds of events and should not automatically be compared as equivalent incidents.

9. Contributing

Contributions that improve NetIris are welcome.

Potential areas for contribution include:

- Adding or improving threat-intelligence ingestion modules.
- Improving data validation and normalization.
- Improving geographic enrichment.
- Enhancing dashboard visualizations.
- Improving documentation.
- Expanding automated tests.
- Reviewing privacy and data-quality controls.

Before submitting changes, contributors should test their work locally and explain the purpose of their proposed changes.

10. Project Resources

- Repository: https://github.com/boaz205-lab/netiris
- Project README: "README.md"
- Data sources: "docs/data_sources.md"
- Privacy documentation: "docs/privacy.md"
- Project background: "docs/about.md"
- Pipeline implementation: "src/pipeline.py"

---

NetIris is an educational and cybersecurity-awareness project. Its published information should be interpreted in the context of its data sources, processing methods, and documented limitations.