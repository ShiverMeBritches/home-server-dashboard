# Tests

Use pytest for the pure logic, passing in a fake "now" so time-based tests are repeatable:

- bytes formatter (`format_bytes`)
- uptime formatter (`format_uptime`)
- weather-code lookup
- the weather cache's "is it still fresh?" check

Run with `pytest` from the repo root.
