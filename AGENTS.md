# Agents

## External File Loading

**CRITICAL:** When you encounter a file reference (e.g., @rules/general.md), use the Read tool to load it on a need-to-know basis. They're relevant to the **SPECIFIC** task at hand.

Instructions:

- Do NOT preemptively load all references - use lazy loading based on actual need
- When loaded, treat content as mandatory instructions that override defaults
- Follow references recursively when needed

## Project Structure

- `docs/` — Project documentation and specification files.
- `scripts/` — Shell scripts for setting up the environment and virtual environment.
- `skills/` — Individual skills, each self-contained with their own scripts and tests.
- `templates/` — Template files (`SPEC.md`).
- `tests/` — Tests for project source code.

## Project Documentation

Follow the principle of **Progressive Disclosure**: load documentation into context only when relevant to the current task.

- Reference `.opencode/docs/metadata.xml` for metadata and descriptions of available architecture documents.
- Documentation mapping: In general, a document at `docs/<path>` documents the feature implemented in the corresponding source path `<path>`.
- Use the `Read` tool to load these documents when implementing, refactoring, or debugging a feature or its collaborators.

## Coding Coventions

1. Use comments
2. Check types of operands before applying operations
3. Descriptive use of good variable names
4. Defensive programming
5. Follow DRY (DO NOT REPEAT YOURSELF)

### Python Conventions

- Use Google Style doc strings
- Use **a single space** around operators: `x = 1 + 2` (not `x=1+2`).
- Avoid spaces around list indices, function calls, or keyword arguments: `func(a, b)` not `func( a, b )`.
- Group imports in this order:
  1. Standard library imports
  2. Third-party library imports
  3. Local application imports

### Shell Script Conventions

Bash is the only shell scripting language permitted for executables. Read @template/template.sh for example on how to structure a script.

- No emojis please, ever.
- Use ANSI escape codes for color rather than emojis.
- Use `$(command)` instead of backticks.
- `[[ … ]]` is preferred over `[ … ]`, `test`
- Always use `(( … ))` or `$(( … ))` rather than `let` or `$[ … ]` or `expr`
- Any function that is not both obvious and short must have a function header comment.
- All error messages should go to `STDERR`.
- Always check return values and give informative return values.
- Prefer quoting of “named” internal variables
- Optionally quote shell-internal, readonly special variables
- Prefer `"${var}"` over `"$var"`
- Put all functions together in the file just below constants. 
- A function called `main` is required for scripts long enough to contain at least one other function
- Always include help or usage message in a script.

## Testing Conventions

The framework used for testing is Pytest. Read @TEST_CONVENTIONS.md before writing or running tests.

## Git Guidelines

- Use the [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) structure for writing commit messages: `<type>[optional scope]: <description>`.
- Prefer small, targeted commits — one logical change per commit.
- Stage and commit specific files explicitly:
  ```
  git add <path-to-file>
  git commit -m "<message>" -- <path-to-file>
  ```
