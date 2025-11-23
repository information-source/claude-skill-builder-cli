# Skill Builder - Quick Start Guide 🚀

Get started with professional skill development in 5 minutes.

## Installation (One Command)

```bash
uv tool install -e .
```

## Your First Skill (30 Seconds)

```bash
skill-builder new error-handling
```

**Interactive prompts:**
```
Skill type: domain
Description: Error handling patterns for TypeScript including try-catch, async errors, custom errors
Keywords: error,exception,try,catch,throw
Purpose: Provide error handling best practices
When to use: When implementing error handling or debugging errors
```

**Result:**
```
✓ Skill created: .claude/skills/error-handling/SKILL.md

Next steps:
1. Edit the skill file to add content
2. Add the rule to skill-rules.json
3. Test triggers: skill-builder test error-handling
```

## Validate Your Work (5 Seconds)

```bash
skill-builder validate .claude/skills/error-handling/SKILL.md
```

**Result:**
```
┌───────────────────────────────────────────┐
│    Validation Results: SKILL.md           │
├──────────┬────────────────────────────────┤
│ Type     │ Message                        │
├──────────┼────────────────────────────────┤
│ INFO     │ Consider adding more examples  │
└──────────┴────────────────────────────────┘

✓ Skill is valid!
```

## Audit All Skills (10 Seconds)

```bash
skill-builder audit .claude/skills
```

**Result:**
```
┌─────────────────────────────────────┐
│      Skills Audit (3 skills)        │
├──────────────┬────────┬──────┬──────┤
│ Skill        │ Status │ Err  │ Warn │
├──────────────┼────────┼──────┼──────┤
│ error-handle │ ✓      │      │   1  │
│ api-design   │ ✓      │      │      │
│ db-patterns  │ ✗      │  1   │   2  │
└──────────────┴────────┴──────┴──────┘

2/3 skills valid
```

## Examples

### Example 1: Guardrail Skill (Prevents Errors)

```bash
skill-builder new database-verification \
  --type guardrail \
  --description "Verify Prisma schema references before queries to prevent runtime errors" \
  --keywords "prisma,database,query,schema" \
  --purpose "Prevent typos in database operations" \
  --when-to-use "Before editing files with Prisma queries"
```

**Generated SKILL.md:**
```markdown
---
name: database-verification
description: Verify Prisma schema references before queries to prevent runtime errors
---

# Database Verification

## Purpose

Prevent typos in database operations

## When to Use This Skill

Before editing files with Prisma queries

## Type: Guardrail

Prevents critical mistakes and errors

## Critical Checks

This skill enforces:
- [Add specific checks here]
- [Add validation rules here]

## Error Prevention

This skill prevents:
- [Add common errors here]
- [Add failure modes here]

...
```

**Generated skill-rules.json entry:**
```json
{
  "database-verification": {
    "type": "guardrail",
    "enforcement": "block",
    "priority": "critical",
    "promptTriggers": {
      "keywords": ["prisma", "database", "query", "schema"]
    },
    "skip": {
      "sessionTracking": true,
      "fileMarkers": ["@skip-validation"]
    },
    "message": "⚠️ Database Verification Check Required\n\nPlease review .claude/skills/database-verification/SKILL.md before proceeding."
  }
}
```

### Example 2: Domain Skill (Best Practices)

```bash
skill-builder new react-patterns \
  --type domain \
  --description "React hooks and component patterns including useState, useEffect, custom hooks, performance optimization" \
  --keywords "react,hooks,component,useState,useEffect" \
  --purpose "Guide React development with modern patterns" \
  --when-to-use "When building React components or discussing architecture"
```

### Example 3: Helper Skill (Suggestions)

```bash
skill-builder new git-workflow \
  --type helper \
  --description "Git best practices for commits, branches, and pull requests" \
  --keywords "git,commit,branch,pr,merge" \
  --purpose "Improve version control workflows" \
  --when-to-use "When discussing git operations"
```

## Common Workflows

### Workflow 1: Create → Validate → Deploy

```bash
# 1. Create
skill-builder new my-skill --type domain

# 2. Edit content
code .claude/skills/my-skill/SKILL.md

# 3. Validate
skill-builder validate .claude/skills/my-skill/SKILL.md

# 4. Add to rules (copy JSON from step 1)
# Edit .claude/skills/skill-rules.json

# 5. Lint rules
skill-builder lint-rules .claude/skills/skill-rules.json

# 6. Test with Claude
claude -p "test my-skill triggers"
```

### Workflow 2: Audit → Fix → Re-audit

```bash
# 1. Audit all
skill-builder audit .claude/skills

# 2. Fix issues
skill-builder validate .claude/skills/problematic-skill/SKILL.md
# Read the errors/warnings, fix them

# 3. Re-audit
skill-builder audit .claude/skills
```

### Workflow 3: Refactor Large Skill

```bash
# 1. Check line count
skill-builder validate .claude/skills/large-skill/SKILL.md

# Output:
# ERROR: SKILL.md exceeds 500-line rule: 687 lines
# INFO: Suggested sections to move to reference files:
#   - Examples (124 lines)
#   - Advanced Patterns (98 lines)

# 2. Extract sections
# Move content to EXAMPLES.md and ADVANCED.md

# 3. Update SKILL.md with links
# See [EXAMPLES.md](EXAMPLES.md) for code examples

# 4. Re-validate
skill-builder validate .claude/skills/large-skill/SKILL.md
```

## Tips & Tricks

### Tip 1: Rich Descriptions Win

❌ **Bad:** `description: Error handling guide`

✅ **Good:** `description: Error handling patterns including try-catch, async errors, custom error classes, error boundaries, error logging, and best practices for TypeScript applications`

### Tip 2: Use Gerunds

❌ `error-handler`
✅ `error-handling`

❌ `test-patterns`
✅ `testing-patterns`

### Tip 3: Progressive Disclosure

When SKILL.md > 400 lines:

```markdown
## Core Concepts

[Brief overview - 50 lines]

For detailed examples: [EXAMPLES.md](EXAMPLES.md)
For advanced patterns: [ADVANCED.md](ADVANCED.md)
```

### Tip 4: Test Triggers

```bash
# Test if keywords trigger
echo '{"prompt":"working with prisma queries"}' | \
  npx tsx .claude/hooks/skill-activation-prompt.ts

# Should suggest your database-verification skill
```

## Validation Checklist

✅ YAML frontmatter with `name` and `description`
✅ Description includes ALL trigger keywords
✅ Under 500 lines (critical!)
✅ Has `## Purpose` section
✅ Has `## When to Use` section
✅ Contains code examples
✅ Reference files have TOC if > 100 lines
✅ Valid entry in skill-rules.json
✅ Tested triggers work

## Error Solutions

### Error: "SKILL.md exceeds 500-line rule"

**Solution:**
```bash
# 1. Identify sections to extract
skill-builder validate path/to/SKILL.md
# Look for "INFO: Suggested sections to move"

# 2. Create reference files
# Move content to EXAMPLES.md, PATTERNS.md, etc.

# 3. Link from SKILL.md
# Add: See [EXAMPLES.md](EXAMPLES.md)
```

### Error: "Missing required field: description"

**Solution:**
```markdown
---
name: my-skill
description: Add detailed description with trigger keywords here
---
```

### Error: "No triggers defined"

**Solution:**
```json
{
  "my-skill": {
    "promptTriggers": {
      "keywords": ["keyword1", "keyword2"]
    }
  }
}
```

## Next Steps

1. **Read the full documentation**: [SKILL_BUILDER_README.md](SKILL_BUILDER_README.md)
2. **Check examples**: See "Examples" section above
3. **Review skill-developer-guide**: `/mnt/skills/user/skill-developer-guide/SKILL.md`
4. **Start creating**: `skill-builder new your-awesome-skill`

## Getting Help

```bash
# Command help
skill-builder --help
skill-builder new --help

# Validation help
skill-builder validate --help

# Check skill-developer-guide
claude -p "open skill-developer-guide"
```

---

**Happy skill building!** 🎉

*Made with Skill Builder CLI - Following Anthropic best practices*
