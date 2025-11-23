# Skill Builder CLI 🛠️

Professional toolkit for creating, validating, and managing Claude Code skills following Anthropic best practices.

## Features

### 🎯 Core Capabilities

- **Generate** new skills from intelligent templates
- **Validate** skills against Anthropic's 500-line rule
- **Lint** skill-rules.json for correctness
- **Audit** all skills in a directory
- **Auto-detect** skill types (guardrail vs domain)
- **Progressive disclosure** enforcement

### ✨ What Makes It Amazing

1. **Intelligent Templates** - Auto-generates proper YAML frontmatter, structure, and skill-rules.json entries
2. **500-Line Rule Enforcement** - Automatically detects when skills exceed limits and suggests sections to extract
3. **Comprehensive Validation** - Checks frontmatter, structure, examples, line counts, and progressive disclosure
4. **Rich Terminal UI** - Beautiful colored output with tables and syntax highlighting
5. **Best Practices Built-In** - Follows all Anthropic guidelines automatically

## Installation

```bash
# From the claude-code-tools repository
cd /path/to/claude-code-tools
uv tool install -e .

# Or install as a development dependency
uv pip install -e ".[dev]"
```

## Quick Start

### Create a New Skill

```bash
skill-builder new my-awesome-skill
```

You'll be prompted for:
- **Type**: guardrail, domain, or helper
- **Description**: Include ALL trigger keywords (max 1024 chars)
- **Keywords**: Comma-separated trigger words
- **Purpose**: What this skill helps with
- **When to use**: Specific scenarios

**Example:**

```bash
$ skill-builder new error-handling-patterns

Skill type (guardrail/domain/helper): domain
Description: Best practices for error handling in TypeScript including try-catch, error boundaries, custom errors, async error handling
Keywords: error, exception, try, catch, throw, error handling
Purpose: Provide comprehensive error handling patterns for TypeScript applications
When to use: When implementing error handling, creating error boundaries, or debugging error flows

✓ Skill created: .claude/skills/error-handling-patterns/SKILL.md

Next steps:
1. Edit the skill file to add content
2. Add the rule to skill-rules.json
3. Test triggers: skill-builder test error-handling-patterns
```

### Validate a Skill

```bash
skill-builder validate .claude/skills/my-skill/SKILL.md
```

**Output:**

```
┌─────────────────────────────────────────────────────┐
│         Validation Results: SKILL.md                │
├──────────┬──────────────────────────────────────────┤
│ Type     │ Message                                  │
├──────────┼──────────────────────────────────────────┤
│ ERROR    │ Missing required field: description      │
│ WARNING  │ Approaching 500-line limit: 487 lines    │
│ INFO     │ Consider gerund form for name            │
└──────────┴──────────────────────────────────────────┘
```

### Validate skill-rules.json

```bash
skill-builder lint-rules .claude/skills/skill-rules.json
```

### Audit All Skills

```bash
skill-builder audit .claude/skills
```

**Output:**

```
┌─────────────────────────────────────────────┐
│      Skills Audit (12 skills)              │
├────────────────────┬────────┬────────┬─────┤
│ Skill              │ Status │ Errors │ Warn│
├────────────────────┼────────┼────────┼─────┤
│ error-handling     │ ✓      │        │  2  │
│ database-patterns  │ ✓      │        │     │
│ api-design         │ ✗      │   1    │  3  │
│ testing-strategy   │ ✓      │        │  1  │
└────────────────────┴────────┴────────┴─────┘

10/12 skills valid
```

## Usage Guide

### Creating Different Skill Types

#### Guardrail Skills

Block critical mistakes that cause errors:

```bash
skill-builder new database-verification \
  --type guardrail \
  --description "Verify database column and table names before Prisma queries to prevent runtime errors" \
  --keywords "prisma,database,schema,query,table,column" \
  --purpose "Prevent runtime errors from typos in database queries" \
  --when-to-use "Before editing files that contain Prisma queries"
```

**Generated rule:**
```json
{
  "database-verification": {
    "type": "guardrail",
    "enforcement": "block",
    "priority": "critical",
    "promptTriggers": {
      "keywords": ["prisma", "database", "schema", "query", "table", "column"]
    },
    "skip": {
      "sessionTracking": true,
      "fileMarkers": ["@skip-validation"]
    },
    "message": "⚠️ Database Verification Check Required\n\nPlease review .claude/skills/database-verification/SKILL.md before proceeding."
  }
}
```

#### Domain Skills

Provide comprehensive guidance:

```bash
skill-builder new react-best-practices \
  --type domain \
  --description "React and TypeScript best practices including hooks, components, state management, performance optimization" \
  --keywords "react,hooks,component,typescript,state,props" \
  --purpose "Guide React development with modern best practices" \
  --when-to-use "When working on React components or discussing architecture"
```

**Generated rule:**
```json
{
  "react-best-practices": {
    "type": "domain",
    "enforcement": "suggest",
    "priority": "high",
    "promptTriggers": {
      "keywords": ["react", "hooks", "component", "typescript", "state", "props"]
    }
  }
}
```

#### Helper Skills

Offer helpful suggestions:

```bash
skill-builder new git-workflow \
  --type helper \
  --description "Git workflow best practices for commit messages, branching, and pull requests" \
  --keywords "git,commit,branch,pull request,merge" \
  --purpose "Improve git workflow and collaboration" \
  --when-to-use "When discussing git operations or code review"
```

### Validation Rules

The validator checks for:

#### ✅ Required Elements

- YAML frontmatter with `name` and `description`
- Main heading (`# Title`)
- Purpose section (`## Purpose`)
- When to Use section (`## When to Use`)

#### 📏 Size Constraints

- **CRITICAL**: SKILL.md must be under 500 lines (Anthropic's 500-line rule)
- **WARNING**: Alert at 400+ lines
- **SUGGESTION**: Identify sections to extract to reference files
- Reference files > 100 lines need table of contents

#### 📚 Progressive Disclosure

- Skills > 400 lines should have reference files
- Reference files should link from main SKILL.md
- Deep nesting (> 1 level) is discouraged

#### 💡 Content Quality

- At least 2 code examples
- Proper YAML frontmatter format
- Description length (50-1024 chars)
- Name format (lowercase, hyphens)
- Gerund naming preference (verb + -ing)

### Best Practices

#### 1. Start Small, Iterate

```bash
# Create minimal skill
skill-builder new my-skill --type domain

# Test with real usage
claude -p "using my-skill"

# Expand based on what's actually needed
# Add reference files only when SKILL.md > 400 lines
```

#### 2. Rich Descriptions

Include ALL trigger keywords in the description:

```markdown
---
description: React hooks best practices including useState, useEffect, useCallback, useMemo, custom hooks, hook rules, dependency arrays, performance optimization, and common pitfalls
---
```

#### 3. Progressive Disclosure

When SKILL.md approaches 500 lines:

```markdown
## Core Patterns

[Brief overview here]

For detailed examples, see [PATTERNS.md](PATTERNS.md)
```

Then create `PATTERNS.md`:

```markdown
# React Patterns Reference

## Table of Contents

- [Hook Patterns](#hook-patterns)
- [Component Patterns](#component-patterns)
- [State Management](#state-management)

## Hook Patterns

[Detailed content here]
```

#### 4. Gerund Names

Prefer verb + -ing form:

- ✅ `error-handling` not `error-handler`
- ✅ `testing-patterns` not `test-patterns`
- ✅ `debugging-guide` not `debug-guide`

Exception: Reference/guide names are fine
- ✅ `api-reference`
- ✅ `style-guide`

## Advanced Features

### Custom Output Directory

```bash
skill-builder new my-skill --output-dir /custom/path
```

### Automated CI/CD

Add to your CI pipeline:

```yaml
# .github/workflows/validate-skills.yml
name: Validate Skills

on: [push, pull_request]

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - run: pip install -e .
      - run: skill-builder audit .claude/skills
      - run: skill-builder lint-rules .claude/skills/skill-rules.json
```

### Pre-commit Hook

```bash
# .git/hooks/pre-commit
#!/bin/bash
skill-builder audit .claude/skills
if [ $? -ne 0 ]; then
    echo "Skill validation failed!"
    exit 1
fi
```

## Troubleshooting

### "Missing required field: name"

Add YAML frontmatter:

```markdown
---
name: my-skill
description: Brief description
---
```

### "SKILL.md exceeds 500-line rule"

Move content to reference files:

```bash
# 1. Identify long sections
skill-builder validate .claude/skills/my-skill/SKILL.md

# Output will suggest sections to extract:
# INFO: Suggested sections to move to reference files:
#   - Examples (87 lines)
#   - Advanced Patterns (124 lines)

# 2. Create reference file
# Move content from SKILL.md to ADVANCED.md

# 3. Link from SKILL.md
# See [ADVANCED.md](ADVANCED.md) for detailed patterns
```

### "No triggers defined"

Add at least one trigger type:

```json
{
  "promptTriggers": {
    "keywords": ["keyword1", "keyword2"]
  }
}
```

Or:

```json
{
  "fileTriggers": {
    "paths": ["src/**/*.ts"]
  }
}
```

## API Reference

### SkillValidator

```python
from claude_code_tools.skill_builder import SkillValidator

validator = SkillValidator()
is_valid, errors, warnings, info = validator.validate_skill_file(Path('SKILL.md'))
```

### SkillGenerator

```python
from claude_code_tools.skill_builder import SkillGenerator

generator = SkillGenerator()
skill_file, skill_rule = generator.generate_skill(
    name='my-skill',
    skill_type='domain',
    description='Description with keywords',
    keywords=['keyword1', 'keyword2'],
    purpose='What this helps with',
    when_to_use='When to use it'
)
```

### SkillRulesManager

```python
from claude_code_tools.skill_builder import SkillRulesManager

manager = SkillRulesManager()
manager.add_skill('my-skill', rule_dict)
manager.save()
```

## Examples

### Complete Workflow

```bash
# 1. Create skill
skill-builder new api-design \
  --type domain \
  --description "RESTful API design patterns including endpoint structure, HTTP methods, status codes, error handling, versioning, and best practices" \
  --keywords "api,rest,endpoint,http,status,error"

# 2. Edit the generated file
code .claude/skills/api-design/SKILL.md

# 3. Validate
skill-builder validate .claude/skills/api-design/SKILL.md

# 4. Add rule to skill-rules.json
# (Copy the JSON from step 1 output)

# 5. Lint rules
skill-builder lint-rules .claude/skills/skill-rules.json

# 6. Test with Claude Code
claude -p "design a REST api for a blog"
```

### Batch Validation

```bash
# Validate all skills
for skill in .claude/skills/*/SKILL.md; do
    echo "Validating $skill..."
    skill-builder validate "$skill" || true
done

# Or use audit
skill-builder audit .claude/skills
```

## Integration with Existing Tools

### With find-session

```bash
# Find sessions where you discussed skills
fs "skill,trigger,validation"
```

### With vault

```bash
# Backup skill configurations
vault encrypt  # Backs up .env with API keys

# Skills are in git, but you can backup the directory
tar -czf skills-backup.tar.gz .claude/skills/
```

## Contributing

Built with love following the [skill-developer-guide](/mnt/skills/user/skill-developer-guide/SKILL.md) specifications.

### Adding New Validation Rules

```python
# In SkillValidator class
def _check_custom_rule(self, content: str):
    """Add your custom validation"""
    if not condition:
        self.warnings.append("Your message")
```

### Adding New Skill Types

```python
# In SkillGenerator.SKILL_TYPES
SKILL_TYPES = {
    'custom': {
        'enforcement': 'suggest',
        'priority': 'medium',
        'description': 'Your description'
    }
}
```

## Acknowledgements

Built following Anthropic's best practices including:
- 500-line rule for skills
- Progressive disclosure pattern
- Gerund naming conventions
- Rich frontmatter descriptions
- Testing before extensive documentation

## License

MIT - Part of the claude-code-tools project

---

**Made with ❤️ and Claude Code** 🚀
