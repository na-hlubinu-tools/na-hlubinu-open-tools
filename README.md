# Na hlubinu Open Tools

An independent MIT-licensed toolkit for multilingual editorial quality checks
in small community and educational projects. Requires Python 3.9+ (standard
library only). No network requests, credentials, production data or publishing.

## Usage

Validate a local JSON array with Czech (`cs`), Slovak (`sk`), English
(`en`) and Ukrainian (`uk`) variants:

```sh
python3 open_tools.py examples/sample.json
python3 batch_tools.py examples/sample.json --size 20
python3 -m unittest discover -s tests -v
```

The validator checks required fields, IDs, field lengths, exact normalized
duplicates within each language, and HTTPS URL syntax. The batch planner first
validates the entire input, then emits a JSON plan containing only item IDs,
deterministic SHA-256 batch fingerprints and counts. It does not publish.
Exit codes: 0 success, 1 validation issues, 2 malformed input or invalid options.

## Limitations
Checks do not prove semantic uniqueness, translation accuracy, source rights,
link availability, editorial correctness or safety. A valid plan is not
authorization to publish. Do not commit real private data, secrets or
production exports. This is a new standalone project, not the existing
website's source code.

## Roadmap
- Cross-batch validation using a local index.
- Optional semantic deduplication and translation QA, evaluated against synthetic fixtures.
- Reproducible benchmarks and release checks.
- Optional budget-controlled API integration, disabled by default.

## Contributing
Submit minimal synthetic examples, reproducible tests and proposed patches.
Avoid personal information, real user records, credentials and confidential data.
Report issues without including private records.

## License
MIT; see LICENSE.

## Česky
Samostatný nástroj pro kontrolu vícejazyčných záznamů a plánování dávek.
Pracuje lokálně, nic neodesílá ani nezveřejňuje. Neobsahuje stávající zdrojový
kód webu ani jeho produkční data.
