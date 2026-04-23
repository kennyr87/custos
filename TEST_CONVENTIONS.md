# Test Conventions

1. Test one logical concept per test
2. Test all possible input/output branches
3. Tests should be independent and repeatable
4. Descriptive names of tests that summarize the behavior being tested
5. Descriptive failure messages

## Naming

Test directories for skills must use Python package-compatible names. Skill names use kebab-case (e.g. `skill-foo`), which is invalid as a Python package name. Replace hyphens with underscores and prefix with `tests_` to form the test directory name.

| Skill name | Test directory |
|---|---|
| `skill-foo` | `tests_skill_foo` |

This avoids naming conflicts with Python's module name resolution mechanism.

## Scenario Structure (Given-When-Then)

All tests must be written using the **Given-When-Then** formula from Behavior-Driven Development (BDD). This makes the intent, action, and expected outcome of every test explicit and readable.

* **Given** — the initial context or preconditions (state of the world before the action)
* **When** — the action or event being tested
* **Then** — the expected outcome or observable result

Use inline comments to clearly label each section:

```python
def test_user_cannot_withdraw_funds_exceeding_balance():
    """
    Feature: Ability to withdraw funds
    Scenario: Funds exceeds balance
    """
    # Given
    account = BankAccount(balance=100)

    # When
    result = account.withdraw(200)

    # Then
    assert result.success is False
    assert result.error == "Insufficient funds"
    assert account.balance == 100
```

**Rules**:

* Every test must have all three sections, each labeled with a `# Given`, `# When`, and `# Then` comment
* The **Given** section sets up fixtures, test doubles, and initial state — do not mix setup into the When or Then sections
* The **When** section contains exactly one action (the behavior under test)
* The **Then** section contains only assertions — no additional logic or state changes
* If a test requires multiple When-Then pairs, split it into separate tests

## Test Doubles

"Test double" is the umbrella term for any object that stands in for a real dependency in a test. There are five distinct kinds — use the right one for the job. **Do not use these terms interchangeably**, especially "stub" and "mock", which have precise and different meanings.

### Taxonomy

* **Dummy** — passed around but never used. Exists only to satisfy a parameter list or interface requirement. Contains no logic.

* **Fake** — a working implementation that takes shortcuts making it unsuitable for production. The canonical example is an in-memory database: it behaves correctly enough for tests but doesn't persist to disk.

* **Stub** — returns canned, pre-programmed responses to calls made during the test. Does not respond to anything outside what is explicitly set up. Verification is done in the **Then** section via normal assertions on the system under test — not on the stub itself.

* **Spy** — a stub that also records information about how it was called (e.g. how many times, with which arguments). You assert on the spy's recorded calls in the **Then** section. Example: a fake email service that tracks the number of messages sent.

* **Mock** — an object **pre-programmed with expectations** that define the calls it must receive. A mock embodies a specification of the protocol between the system under test and its collaborator. Verification happens automatically when the mock is torn down — if the expected calls were not made, the test fails. Use mocks when the *interaction itself* (not just the outcome) is what you are testing.

### Choosing the Right Double

| You want to… | Use… |
|---|---|
| Satisfy a required parameter you don't care about | Dummy |
| Replace infrastructure with a fast, safe equivalent | Fake |
| Control what a dependency returns | Stub |
| Assert *that* and *how* a dependency was called, after the fact | Spy |
| Specify and enforce the exact calls a collaborator must receive | Mock |

### Key Rule: Stubs are not Mocks

This is the most commonly confused distinction.

* A **stub** controls *inputs* to the system under test (what a dependency returns).
* A **mock** verifies *outputs* from the system under test (what calls the SUT makes).

Asserting on a stub's call count or arguments in the **Then** section turns it into a spy or mock. Be intentional about which you are using.

```python
# STUB — controls return value, no call verification
@pytest.fixture
def stub_payment_gateway():
    gateway = PaymentGateway()
    gateway.charge = lambda amount, card: ChargeResult(success=True)
    return gateway

# MOCK — pre-programmed with expectations, verified on teardown
@pytest.fixture
def mock_email_service(mocker):
    mock = mocker.MagicMock(spec=EmailService)
    mock.send_confirmation.assert_called_once_with(  # expectation set upfront
        recipient="user@example.com"
    )
    return mock

# SPY — records calls for post-hoc assertion
@pytest.fixture
def spy_email_service():
    spy = EmailServiceSpy()  # wraps real impl, records calls
    return spy

def test_order_confirmation_email_is_sent(spy_email_service):
    """
    Feature: Order processing
    Scenario: Confirmation email is sent on successful order
    """
    # Given
    service = OrderService(email_service=spy_email_service)

    # When
    service.place_order(order_id="ord_1", user_email="user@example.com")

    # Then
    assert spy_email_service.send_confirmation_call_count == 1
```

## Fixtures

The goal is to keep tests:

* predictable
* safe (especially around production resources)
* easy to read and maintain
* explicit about intent (unit vs integration vs e2e)

These rules apply to **all pytest-based tests** in this codebase.

### `tests/conftest.py` — Shared Infrastructure & Policy

`tests/conftest.py` is the **global fixture API**.

It is responsible for:

* Shared fixtures used across multiple test suites
* Environment configuration (env vars, flags, guards)
* Infrastructure setup (DB clients, containers, API clients)
* Test doubles used broadly (fakes, stubs, spies, mocks)
* Safety checks (e.g. blocking prod access by default)

**Rules**:

* Fixtures here are considered **public**
* Changes must be made carefully
* Prefer stable, abstraction-level names (e.g. `db`, not `mongodb_container`)
* Name fixtures after the role they play and the double type they represent (e.g. `stub_payment_gateway`, `fake_user_repository`, `mock_audit_logger`)

Example:

```python
# tests/conftest.py
@pytest.fixture(scope="session")
def mongodb_client():
    """Default MongoDB client backed by a docker test container."""
    ...
```

### Folder-level `conftest.py` — Overrides & Specialization

Folder-level `conftest.py` files are used to **override or specialize** global fixtures.

Typical use cases:

* e2e tests using different infrastructure
* prod or preflight checks
* different auth or configuration strategies

Overrides are done by **redefining a fixture with the same name**.

Example:

```text
tests/
├── conftest.py          # default mongodb_client (docker)
└── preflight/
    ├── conftest.py      # override mongodb_client (prod)
    └── test_flows.py
```

```python
# tests/preflight/conftest.py
@pytest.fixture(scope="session")
def mongodb_client():
    """MongoDB client pointing at production (read-only)."""
    ...
```

**Rules**:

* Never import fixtures directly from another `conftest.py`
* Let pytest resolve fixtures by name and proximity
* Folder structure should make intent obvious

### Test Files — Input Data & Scenario Fixtures

Fixtures defined **inside test files** are used for:

* Input data
* Example payloads
* Domain objects
* Scenario-specific setup

These fixtures are considered **private to the test module**.

Example:

```python
# tests/unit/test_user.py
@pytest.fixture
def valid_user_payload():
    return {
        "id": "user_123",
        "email": "user@example.com",
    }
```

**Rules**:

* Use test-file fixtures for data, not infrastructure
* Prefer clarity over reuse
* If a fixture is needed by multiple files, consider promoting it to `conftest.py`

## Markers

Markers are declared in `pyproject.toml` and applied at the **module level** using `pytestmark`.

```python
pytestmark = pytest.mark.unit
```
### Available Markers

| Marker | When to use |
|---|---|
| `unit` | Use for tests that exercise a single function or class in isolation.|
| `integration` | Use for tests that exercise two or more real components working together. |
| `e2e` | Use for tests that exercise a complete user-facing workflow from entry point to final output.|
| `skills` | Use for tests that validate a skill's behaviour in this repository (i.e. tests living under `skills/`). Apply this marker in addition to `unit` or `integration` as appropriate. |

### Default Test Run

The default `pytest` invocation (configured in `pyproject.toml`) runs all tests marked `unit` or `integration`. Tests marked only `e2e` or `skills` are excluded unless explicitly selected:

```bash
pytest -m e2e
pytest -m skills
```
