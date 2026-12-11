# Data Sources

The dashboard pipeline currently consumes the automated feeds below. The
dashboard reports aggregates from these feeds; they are not a complete record
of cybercrime or attacks affecting Africa.

## Automated dashboard feeds

### CISA Known Exploited Vulnerabilities (KEV)

- **Feed:** [CISA KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)
- **Pipeline endpoint:** [CISA KEV JSON](https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json)
- **Use:** Known exploited vulnerability records. These are CVEs, not geolocated IP events, so they are labeled global and do not produce map markers.
- **Access:** Public feed; consult CISA's terms and attribution guidance when reusing the data.

### MalwareBazaar

- **Feed:** [MalwareBazaar API](https://bazaar.abuse.ch/api/)
- **Pipeline endpoint:** `https://mb-api.abuse.ch/api/v1/`
- **Use:** Recent malware sample records. The current ingestor keeps records with an associated IP for internal geolocation; raw indicators are not included in the public dashboard files.
- **Access:** Requires an abuse.ch authentication key. The key must be stored as `ABUSECH_AUTH_KEY` in local `.env` or as a GitHub Actions secret.
- **Terms:** Follow the provider's [API documentation and terms](https://bazaar.abuse.ch/api/).

## Configured but not active

URLhaus ingestion code and a feed entry exist in the repository, but the
current pipeline does not call that ingestor. It is marked disabled in
`config/sources.yaml` until it is integrated and validated. URLhaus data must
not be described as part of the published dashboard until then.

## Context and research references

The following reports provide broader context; they are not ingested by the
automated dashboard pipeline:

### Communications Authority of Kenya (National KE-CIRT/CC)

- **Report:** Cyber Security Report Q1 2026-2027
- [Report link](https://www.ca.go.ke/sites/default/files/2026-10Cyber%20Security%20Report%20Q1%202026-2027.pdf)
- **Date checked:** November 2, 2026
- **Attribution:** Communications Authority of Kenya.

### INTERPOL African Cyberthreat Assessment

- **Report:** African Cyberthreat Assessment Report 2026
- [Report link](https://www.interpol.int/Media/Documents/Publications/Cybercrime/African-Cyberthreat-Assessment-Report-2026)
- **Date checked:** November 2, 2026
- **Attribution:** INTERPOL.
