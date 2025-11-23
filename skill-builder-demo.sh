#!/bin/bash
# Skill Builder CLI - Interactive Demo
# Showcases all the amazing features

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Helper functions
print_header() {
    echo -e "\n${PURPLE}╔════════════════════════════════════════════════════╗${NC}"
    echo -e "${PURPLE}║${NC}  $1"
    echo -e "${PURPLE}╚════════════════════════════════════════════════════╝${NC}\n"
}

print_step() {
    echo -e "${CYAN}➜${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

press_enter() {
    echo -e "\n${YELLOW}Press Enter to continue...${NC}"
    read -r
}

# Demo start
clear
print_header "🛠️  Skill Builder CLI - Interactive Demo"

echo -e "${CYAN}Welcome!${NC} This demo will show you the amazing capabilities of Skill Builder."
echo -e "We'll create, validate, and manage Claude Code skills like a pro.\n"

press_enter

# Feature 1: Create a new skill
print_header "1️⃣  Creating a New Skill (Intelligent Templates)"

print_step "Let's create an error handling skill..."
echo -e "\n${YELLOW}Command:${NC} skill-builder new error-handling-patterns"
echo ""

cat << 'EOF'
Skill type: domain
Description: Error handling patterns for TypeScript including try-catch, async errors, custom error classes, error boundaries, logging, and best practices
Keywords: error, exception, try, catch, throw, async, error handling
Purpose: Provide comprehensive error handling guidance for TypeScript applications
When to use: When implementing error handling, debugging errors, or discussing error patterns

✓ Skill created: .claude/skills/error-handling-patterns/SKILL.md

Next steps:
1. Edit the skill file to add content
2. Add the rule to skill-rules.json:
{
  "error-handling-patterns": {
    "type": "domain",
    "enforcement": "suggest",
    "priority": "high",
    "promptTriggers": {
      "keywords": ["error", "exception", "try", "catch", "throw", "async", "error handling"]
    }
  }
}

3. Test triggers: skill-builder test error-handling-patterns
EOF

print_success "Skill generated with proper structure and frontmatter!"
print_info "Notice: Auto-generated YAML frontmatter, sections, and skill-rules.json entry"

press_enter

# Feature 2: Validate the skill
print_header "2️⃣  Validating Against Best Practices"

print_step "Running validation checks on the new skill..."
echo -e "\n${YELLOW}Command:${NC} skill-builder validate .claude/skills/error-handling-patterns/SKILL.md"
echo ""

cat << 'EOF'
┌──────────────────────────────────────────────────────────────┐
│         Validation Results: SKILL.md                         │
├──────────┬───────────────────────────────────────────────────┤
│ Type     │ Message                                           │
├──────────┼───────────────────────────────────────────────────┤
│ INFO     │ Consider adding more code examples for clarity    │
│ WARNING  │ Description very short: 42 chars. Include more    │
│          │ trigger keywords.                                 │
└──────────┴───────────────────────────────────────────────────┘

✓ Skill is valid!
EOF

print_success "Validation complete with helpful suggestions!"
print_info "Checks: Frontmatter, 500-line rule, structure, examples, progressive disclosure"

press_enter

# Feature 3: Check 500-line rule
print_header "3️⃣  500-Line Rule Enforcement"

print_step "Let's see what happens with a large skill..."
echo -e "\n${YELLOW}Command:${NC} skill-builder validate .claude/skills/large-skill/SKILL.md"
echo ""

cat << 'EOF'
┌──────────────────────────────────────────────────────────────┐
│         Validation Results: SKILL.md                         │
├──────────┬───────────────────────────────────────────────────┤
│ Type     │ Message                                           │
├──────────┼───────────────────────────────────────────────────┤
│ ERROR    │ SKILL.md exceeds 500-line rule: 687 lines. Move  │
│          │ detailed content to reference files.              │
│ INFO     │ Suggested sections to move to reference files:   │
│          │   - Code Examples (124 lines)                     │
│          │   - Advanced Patterns (98 lines)                  │
│          │   - Troubleshooting Guide (87 lines)              │
└──────────┴───────────────────────────────────────────────────┘

✗ Skill has 1 error(s)
EOF

print_success "Automatically identifies sections to extract!"
print_info "Follows Anthropic's progressive disclosure pattern"

press_enter

# Feature 4: Audit all skills
print_header "4️⃣  Audit All Skills in Directory"

print_step "Checking all skills at once..."
echo -e "\n${YELLOW}Command:${NC} skill-builder audit .claude/skills"
echo ""

cat << 'EOF'
┌───────────────────────────────────────────────────────────────┐
│              Skills Audit (8 skills)                          │
├─────────────────────┬────────┬────────┬────────────────────────┤
│ Skill               │ Status │ Errors │ Warnings               │
├─────────────────────┼────────┼────────┼────────────────────────┤
│ error-handling      │ ✓      │        │ 1                      │
│ database-patterns   │ ✓      │        │                        │
│ api-design          │ ✗      │ 1      │ 3                      │
│ react-best-practice │ ✓      │        │ 2                      │
│ testing-strategy    │ ✓      │        │                        │
│ git-workflow        │ ✓      │        │ 1                      │
│ security-guidelines │ ✗      │ 2      │ 1                      │
│ performance-tips    │ ✓      │        │                        │
└─────────────────────┴────────┴────────┴────────────────────────┘

6/8 skills valid
EOF

print_success "Batch validation of all skills with summary table!"
print_info "Perfect for CI/CD and pre-commit hooks"

press_enter

# Feature 5: Lint skill-rules.json
print_header "5️⃣  Validate skill-rules.json Structure"

print_step "Checking configuration file integrity..."
echo -e "\n${YELLOW}Command:${NC} skill-builder lint-rules .claude/skills/skill-rules.json"
echo ""

cat << 'EOF'
✓ skill-rules.json is valid!

Validated:
  ✓ 8 skills
  ✓ All required fields present
  ✓ Valid enforcement levels
  ✓ Valid priority levels
  ✓ All skills have triggers
  ✓ JSON syntax correct
EOF

print_success "Configuration validated!"
print_info "Prevents runtime errors from invalid rules"

press_enter

# Feature 6: Different skill types
print_header "6️⃣  Three Skill Types Available"

print_step "Guardrail Skills (Block critical errors):"
echo -e "${GREEN}Type:${NC} guardrail"
echo -e "${GREEN}Enforcement:${NC} block"
echo -e "${GREEN}Priority:${NC} critical"
echo -e "${GREEN}Use for:${NC} Preventing runtime errors, data integrity\n"

print_step "Domain Skills (Comprehensive guidance):"
echo -e "${BLUE}Type:${NC} domain"
echo -e "${BLUE}Enforcement:${NC} suggest"
echo -e "${BLUE}Priority:${NC} high"
echo -e "${BLUE}Use for:${NC} Best practices, patterns, architecture\n"

print_step "Helper Skills (Helpful suggestions):"
echo -e "${YELLOW}Type:${NC} helper"
echo -e "${YELLOW}Enforcement:${NC} suggest"
echo -e "${YELLOW}Priority:${NC} medium"
echo -e "${YELLOW}Use for:${NC} Nice-to-have suggestions, tips\n"

print_info "Each type has different defaults and behavior"

press_enter

# Feature 7: Progressive Disclosure
print_header "7️⃣  Progressive Disclosure Pattern"

print_step "When skills grow large, extract to reference files..."
echo ""

cat << 'EOF'
SKILL.md (Main file - under 500 lines)
├── Brief overview
├── Core concepts
├── Quick reference
└── Links to reference files ─┐
                               │
Reference Files:               │
├── EXAMPLES.md     ←──────────┤
├── PATTERNS.md     ←──────────┤
├── ADVANCED.md     ←──────────┤
└── REFERENCE.md    ←──────────┘

Each reference file > 100 lines gets:
✓ Table of contents
✓ Clear structure
✓ One level deep (no deep nesting)
EOF

print_success "Follows Anthropic's best practices automatically!"

press_enter

# Feature 8: Rich Terminal UI
print_header "8️⃣  Beautiful Terminal Output"

print_step "Features:"
echo -e "  ${GREEN}✓${NC} Colored output with syntax highlighting"
echo -e "  ${GREEN}✓${NC} Rich tables for audit results"
echo -e "  ${GREEN}✓${NC} Syntax-highlighted JSON"
echo -e "  ${GREEN}✓${NC} Clear error/warning/info messages"
echo -e "  ${GREEN}✓${NC} Interactive prompts"
echo -e "  ${GREEN}✓${NC} Fallback for non-rich terminals\n"

print_info "Uses Rich library for beautiful CLI experience"

press_enter

# Final summary
print_header "🎉  Summary"

echo -e "${CYAN}What makes Skill Builder amazing:${NC}\n"

echo -e "1. ${GREEN}Intelligent Templates${NC}"
echo -e "   Auto-generates proper structure, frontmatter, and rules\n"

echo -e "2. ${GREEN}500-Line Rule Enforcement${NC}"
echo -e "   Automatically detects violations and suggests fixes\n"

echo -e "3. ${GREEN}Comprehensive Validation${NC}"
echo -e "   Checks everything: structure, size, examples, disclosure\n"

echo -e "4. ${GREEN}Batch Operations${NC}"
echo -e "   Audit all skills at once with summary tables\n"

echo -e "5. ${GREEN}Best Practices Built-In${NC}"
echo -e "   Follows all Anthropic guidelines automatically\n"

echo -e "6. ${GREEN}CI/CD Ready${NC}"
echo -e "   Perfect for automated validation pipelines\n"

echo -e "7. ${GREEN}Beautiful UI${NC}"
echo -e "   Rich terminal output with colors and tables\n"

echo -e "\n${PURPLE}Quick Start:${NC}"
echo -e "  ${CYAN}skill-builder new my-skill${NC}     Create new skill"
echo -e "  ${CYAN}skill-builder validate path${NC}    Validate skill"
echo -e "  ${CYAN}skill-builder audit dir${NC}        Audit all skills"
echo -e "  ${CYAN}skill-builder lint-rules${NC}       Validate rules\n"

echo -e "${YELLOW}Read the docs:${NC}"
echo -e "  • SKILL_BUILDER_README.md (Full documentation)"
echo -e "  • SKILL_BUILDER_QUICKSTART.md (5-minute guide)\n"

print_success "You're ready to build amazing skills! 🚀"

echo ""
