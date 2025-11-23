#!/usr/bin/env python3
"""
Skill Builder CLI - Professional skill development toolkit for Claude Code

Features:
- Generate new skills from intelligent templates
- Validate skills against Anthropic best practices
- Test triggers interactively
- Lint existing skills for compliance
- Manage skill-rules.json entries
- Auto-detect skill type (guardrail vs domain)
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime

try:
    import click
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.syntax import Syntax
    from rich.prompt import Prompt, Confirm
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False
    import click

console = Console() if RICH_AVAILABLE else None


class SkillValidator:
    """Validates skills against Anthropic best practices"""
    
    MAX_SKILL_LINES = 500
    MAX_DESCRIPTION_CHARS = 1024
    MAX_REFERENCE_LINES = 100  # TOC threshold
    
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.info = []
    
    def validate_skill_file(self, skill_path: Path) -> Tuple[bool, List[str], List[str], List[str]]:
        """Validate a SKILL.md file against best practices"""
        self.errors = []
        self.warnings = []
        self.info = []
        
        if not skill_path.exists():
            self.errors.append(f"Skill file not found: {skill_path}")
            return False, self.errors, self.warnings, self.info
        
        content = skill_path.read_text(encoding='utf-8')
        lines = content.split('\n')
        
        # Check frontmatter
        self._check_frontmatter(content, lines)
        
        # Check line count (500-line rule)
        self._check_line_count(lines, skill_path)
        
        # Check structure
        self._check_structure(content, lines)
        
        # Check for reference files if over limit
        self._check_progressive_disclosure(skill_path, lines)
        
        # Check examples
        self._check_examples(content)
        
        is_valid = len(self.errors) == 0
        return is_valid, self.errors, self.warnings, self.info
    
    def _check_frontmatter(self, content: str, lines: List[str]):
        """Validate YAML frontmatter"""
        if not content.startswith('---\n'):
            self.errors.append("Missing YAML frontmatter (must start with ---)")
            return
        
        # Find closing ---
        try:
            end_idx = content.index('\n---\n', 4)
            frontmatter = content[4:end_idx]
        except ValueError:
            self.errors.append("Unclosed YAML frontmatter (missing closing ---)")
            return
        
        # Check required fields
        if 'name:' not in frontmatter:
            self.errors.append("Missing required field: name")
        if 'description:' not in frontmatter:
            self.errors.append("Missing required field: description")
        
        # Validate description length
        desc_match = re.search(r'description:\s*(.+?)(?=\n\w+:|$)', frontmatter, re.DOTALL)
        if desc_match:
            desc = desc_match.group(1).strip()
            if len(desc) > self.MAX_DESCRIPTION_CHARS:
                self.errors.append(
                    f"Description too long: {len(desc)} chars (max {self.MAX_DESCRIPTION_CHARS})"
                )
            if len(desc) < 50:
                self.warnings.append(
                    f"Description very short: {len(desc)} chars. Include more trigger keywords."
                )
        
        # Check name format
        name_match = re.search(r'name:\s*(\S+)', frontmatter)
        if name_match:
            name = name_match.group(1)
            if not re.match(r'^[a-z][a-z0-9-]*$', name):
                self.warnings.append(
                    f"Name '{name}' doesn't follow convention (lowercase, hyphens only)"
                )
            if not name.endswith('ing') and not any(word in name for word in ['guide', 'guidelines', 'reference']):
                self.info.append(
                    f"Consider gerund form (verb + -ing) for name: e.g., '{name}' → 'using-{name}'"
                )
    
    def _check_line_count(self, lines: List[str], skill_path: Path):
        """Check 500-line rule"""
        line_count = len(lines)
        
        if line_count > self.MAX_SKILL_LINES:
            self.errors.append(
                f"SKILL.md exceeds 500-line rule: {line_count} lines. "
                f"Move detailed content to reference files."
            )
            
            # Suggest what to extract
            sections = self._find_long_sections(lines)
            if sections:
                self.info.append("Suggested sections to move to reference files:")
                for section, line_count in sections[:3]:
                    self.info.append(f"  - {section} ({line_count} lines)")
        elif line_count > 400:
            self.warnings.append(
                f"Approaching 500-line limit: {line_count} lines. "
                f"Consider progressive disclosure."
            )
    
    def _find_long_sections(self, lines: List[str]) -> List[Tuple[str, int]]:
        """Find sections that could be extracted to reference files"""
        sections = []
        current_section = None
        section_lines = 0
        
        for line in lines:
            if line.startswith('##'):
                if current_section and section_lines > 50:
                    sections.append((current_section, section_lines))
                current_section = line.strip('# ').strip()
                section_lines = 0
            else:
                section_lines += 1
        
        if current_section and section_lines > 50:
            sections.append((current_section, section_lines))
        
        return sorted(sections, key=lambda x: x[1], reverse=True)
    
    def _check_structure(self, content: str, lines: List[str]):
        """Check for required structural elements"""
        # Check for main heading
        if not re.search(r'^#\s+', content, re.MULTILINE):
            self.warnings.append("Missing main heading (# Title)")
        
        # Check for Purpose section
        if '## Purpose' not in content and '# Purpose' not in content:
            self.warnings.append("Missing '## Purpose' section")
        
        # Check for When to Use section
        if 'When to Use' not in content and 'When to Trigger' not in content:
            self.warnings.append("Missing 'When to Use' section")
    
    def _check_progressive_disclosure(self, skill_path: Path, lines: List[str]):
        """Check for proper use of reference files"""
        skill_dir = skill_path.parent
        
        # If over 400 lines, should have reference files
        if len(lines) > 400:
            ref_files = list(skill_dir.glob('*.md'))
            ref_files = [f for f in ref_files if f.name != 'SKILL.md']
            
            if not ref_files:
                self.warnings.append(
                    "No reference files found. Use progressive disclosure for content > 400 lines."
                )
        
        # Check reference files for TOC
        for ref_file in skill_dir.glob('*.md'):
            if ref_file.name == 'SKILL.md':
                continue
            
            ref_content = ref_file.read_text(encoding='utf-8')
            ref_lines = ref_content.split('\n')
            
            if len(ref_lines) > self.MAX_REFERENCE_LINES:
                # Check for table of contents
                if '## Table of Contents' not in ref_content and '[TOC]' not in ref_content:
                    self.warnings.append(
                        f"{ref_file.name} exceeds {self.MAX_REFERENCE_LINES} lines "
                        f"({len(ref_lines)} lines) - add table of contents"
                    )
    
    def _check_examples(self, content: str):
        """Check for code examples"""
        code_blocks = re.findall(r'```[\w]*\n', content)
        
        if not code_blocks:
            self.warnings.append("No code examples found. Add concrete examples.")
        elif len(code_blocks) < 2:
            self.info.append("Consider adding more code examples for clarity.")


class SkillGenerator:
    """Generates new skills from intelligent templates"""
    
    SKILL_TYPES = {
        'guardrail': {
            'enforcement': 'block',
            'priority': 'critical',
            'description': 'Prevents critical mistakes and errors'
        },
        'domain': {
            'enforcement': 'suggest',
            'priority': 'high',
            'description': 'Provides comprehensive guidance for a specific area'
        },
        'helper': {
            'enforcement': 'suggest',
            'priority': 'medium',
            'description': 'Offers helpful suggestions and best practices'
        }
    }
    
    def generate_skill(
        self,
        name: str,
        skill_type: str,
        description: str,
        keywords: List[str],
        purpose: str,
        when_to_use: str,
        examples: Optional[str] = None,
        output_dir: Optional[Path] = None
    ) -> Tuple[Path, Dict]:
        """Generate a new skill with proper structure"""
        
        if output_dir is None:
            output_dir = Path.cwd() / '.claude' / 'skills'
        
        skill_dir = output_dir / name
        skill_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate SKILL.md
        skill_content = self._generate_skill_markdown(
            name, skill_type, description, purpose, when_to_use, examples
        )
        
        skill_file = skill_dir / 'SKILL.md'
        skill_file.write_text(skill_content, encoding='utf-8')
        
        # Generate skill-rules.json entry
        skill_rule = self._generate_skill_rule(name, skill_type, keywords)
        
        return skill_file, skill_rule
    
    def _generate_skill_markdown(
        self,
        name: str,
        skill_type: str,
        description: str,
        purpose: str,
        when_to_use: str,
        examples: Optional[str]
    ) -> str:
        """Generate SKILL.md content"""
        
        title = name.replace('-', ' ').title()
        
        content = f"""---
name: {name}
description: {description}
---

# {title}

## Purpose

{purpose}

## When to Use This Skill

{when_to_use}

## Type: {skill_type.title()}

{self.SKILL_TYPES[skill_type]['description']}

"""
        
        if skill_type == 'guardrail':
            content += """## Critical Checks

This skill enforces:
- [Add specific checks here]
- [Add validation rules here]

## Error Prevention

This skill prevents:
- [Add common errors here]
- [Add failure modes here]

"""
        
        if examples:
            content += f"""## Examples

{examples}

"""
        
        content += """## Best Practices

[Add best practices here]

## Common Pitfalls

[Add common mistakes to avoid here]

---

**Status**: NEW - Generated on """ + datetime.now().strftime('%Y-%m-%d') + """
**Line Count**: < 500 (following 500-line rule) ✅

**Next Steps**:
1. Fill in the content sections with real information
2. Add concrete code examples
3. Test trigger patterns
4. Iterate based on usage
"""
        
        return content
    
    def _generate_skill_rule(
        self,
        name: str,
        skill_type: str,
        keywords: List[str]
    ) -> Dict:
        """Generate skill-rules.json entry"""
        
        type_config = self.SKILL_TYPES[skill_type]
        
        rule = {
            "type": skill_type,
            "enforcement": type_config['enforcement'],
            "priority": type_config['priority'],
            "promptTriggers": {
                "keywords": keywords
            }
        }
        
        # Add guardrail-specific config
        if skill_type == 'guardrail':
            rule["skip"] = {
                "sessionTracking": True,
                "fileMarkers": ["@skip-validation"]
            }
            rule["message"] = f"⚠️ {name.replace('-', ' ').title()} Check Required\n\nPlease review .claude/skills/{name}/SKILL.md before proceeding."
        
        return {name: rule}


class SkillRulesManager:
    """Manages skill-rules.json file"""
    
    def __init__(self, rules_path: Optional[Path] = None):
        if rules_path is None:
            rules_path = Path.cwd() / '.claude' / 'skills' / 'skill-rules.json'
        
        self.rules_path = rules_path
        self.rules = {}
        
        if rules_path.exists():
            self.load()
    
    def load(self):
        """Load skill-rules.json"""
        try:
            self.rules = json.loads(self.rules_path.read_text(encoding='utf-8'))
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in skill-rules.json: {e}")
    
    def save(self):
        """Save skill-rules.json"""
        self.rules_path.parent.mkdir(parents=True, exist_ok=True)
        self.rules_path.write_text(
            json.dumps(self.rules, indent=2, ensure_ascii=False) + '\n',
            encoding='utf-8'
        )
    
    def add_skill(self, skill_name: str, rule: Dict):
        """Add a new skill rule"""
        self.rules[skill_name] = rule
        self.save()
    
    def update_skill(self, skill_name: str, updates: Dict):
        """Update an existing skill rule"""
        if skill_name not in self.rules:
            raise KeyError(f"Skill '{skill_name}' not found in rules")
        
        self.rules[skill_name].update(updates)
        self.save()
    
    def remove_skill(self, skill_name: str):
        """Remove a skill rule"""
        if skill_name in self.rules:
            del self.rules[skill_name]
            self.save()
    
    def validate(self) -> Tuple[bool, List[str]]:
        """Validate skill-rules.json structure"""
        errors = []
        
        required_fields = ['type', 'enforcement', 'priority']
        valid_types = ['guardrail', 'domain', 'helper']
        valid_enforcements = ['block', 'suggest', 'warn']
        valid_priorities = ['critical', 'high', 'medium', 'low']
        
        for skill_name, rule in self.rules.items():
            # Check required fields
            for field in required_fields:
                if field not in rule:
                    errors.append(f"{skill_name}: Missing required field '{field}'")
            
            # Validate values
            if 'type' in rule and rule['type'] not in valid_types:
                errors.append(f"{skill_name}: Invalid type '{rule['type']}'")
            
            if 'enforcement' in rule and rule['enforcement'] not in valid_enforcements:
                errors.append(f"{skill_name}: Invalid enforcement '{rule['enforcement']}'")
            
            if 'priority' in rule and rule['priority'] not in valid_priorities:
                errors.append(f"{skill_name}: Invalid priority '{rule['priority']}'")
            
            # Check for triggers
            if 'promptTriggers' not in rule and 'fileTriggers' not in rule:
                errors.append(f"{skill_name}: No triggers defined (need promptTriggers or fileTriggers)")
        
        return len(errors) == 0, errors


# CLI Commands

@click.group()
@click.version_option(version='1.0.0')
def cli():
    """Skill Builder - Professional toolkit for Claude Code skill development"""
    pass


@cli.command()
@click.argument('name')
@click.option('--type', 'skill_type', 
              type=click.Choice(['guardrail', 'domain', 'helper']),
              prompt='Skill type',
              help='Type of skill to create')
@click.option('--description', prompt=True, help='Skill description (include trigger keywords)')
@click.option('--keywords', prompt='Keywords (comma-separated)', help='Trigger keywords')
@click.option('--purpose', prompt='Purpose', help='What this skill helps with')
@click.option('--when-to-use', prompt='When to use', help='Specific scenarios')
@click.option('--output-dir', type=click.Path(), help='Output directory')
def new(name: str, skill_type: str, description: str, keywords: str, 
        purpose: str, when_to_use: str, output_dir: Optional[str]):
    """Create a new skill from template"""
    
    # Validate name format
    if not re.match(r'^[a-z][a-z0-9-]*$', name):
        console.print("[red]Error: Name must be lowercase with hyphens only[/red]") if RICH_AVAILABLE else print("Error: Name must be lowercase with hyphens only")
        sys.exit(1)
    
    # Parse keywords
    keyword_list = [k.strip() for k in keywords.split(',')]
    
    # Generate skill
    generator = SkillGenerator()
    output_path = Path(output_dir) if output_dir else None
    
    skill_file, skill_rule = generator.generate_skill(
        name=name,
        skill_type=skill_type,
        description=description,
        keywords=keyword_list,
        purpose=purpose,
        when_to_use=when_to_use,
        output_dir=output_path
    )
    
    if RICH_AVAILABLE:
        console.print(f"\n[green]✓[/green] Skill created: {skill_file}")
        console.print(f"\n[bold]Next steps:[/bold]")
        console.print("1. Edit the skill file to add content")
        console.print("2. Add the rule to skill-rules.json:")
        console.print(Syntax(json.dumps(skill_rule, indent=2), "json", theme="monokai"))
        console.print("\n3. Test triggers: skill-builder test " + name)
    else:
        print(f"\n✓ Skill created: {skill_file}")
        print("\nNext steps:")
        print("1. Edit the skill file to add content")
        print("2. Add the rule to skill-rules.json:")
        print(json.dumps(skill_rule, indent=2))
        print(f"\n3. Test triggers: skill-builder test {name}")


@cli.command()
@click.argument('skill_path', type=click.Path(exists=True))
def validate(skill_path: str):
    """Validate a skill against best practices"""
    
    skill_file = Path(skill_path)
    if skill_file.is_dir():
        skill_file = skill_file / 'SKILL.md'
    
    validator = SkillValidator()
    is_valid, errors, warnings, info = validator.validate_skill_file(skill_file)
    
    if RICH_AVAILABLE:
        # Create results table
        table = Table(title=f"Validation Results: {skill_file.name}", box=box.ROUNDED)
        table.add_column("Type", style="bold")
        table.add_column("Message")
        
        for error in errors:
            table.add_row("[red]ERROR[/red]", error)
        
        for warning in warnings:
            table.add_row("[yellow]WARNING[/yellow]", warning)
        
        for info_msg in info:
            table.add_row("[blue]INFO[/blue]", info_msg)
        
        console.print(table)
        
        if is_valid:
            console.print("\n[green]✓ Skill is valid![/green]")
        else:
            console.print(f"\n[red]✗ Skill has {len(errors)} error(s)[/red]")
    else:
        print(f"\nValidation Results: {skill_file.name}")
        print("=" * 60)
        
        for error in errors:
            print(f"ERROR: {error}")
        
        for warning in warnings:
            print(f"WARNING: {warning}")
        
        for info_msg in info:
            print(f"INFO: {info_msg}")
        
        if is_valid:
            print("\n✓ Skill is valid!")
        else:
            print(f"\n✗ Skill has {len(errors)} error(s)")
    
    sys.exit(0 if is_valid else 1)


@cli.command()
@click.option('--rules-file', type=click.Path(), 
              default='.claude/skills/skill-rules.json',
              help='Path to skill-rules.json')
def lint_rules(rules_file: str):
    """Validate skill-rules.json structure"""
    
    rules_path = Path(rules_file)
    
    if not rules_path.exists():
        console.print(f"[red]Error: {rules_path} not found[/red]") if RICH_AVAILABLE else print(f"Error: {rules_path} not found")
        sys.exit(1)
    
    manager = SkillRulesManager(rules_path)
    is_valid, errors = manager.validate()
    
    if RICH_AVAILABLE:
        if is_valid:
            console.print("\n[green]✓ skill-rules.json is valid![/green]")
        else:
            console.print("\n[red]skill-rules.json has errors:[/red]")
            for error in errors:
                console.print(f"  • {error}")
    else:
        if is_valid:
            print("\n✓ skill-rules.json is valid!")
        else:
            print("\nskill-rules.json has errors:")
            for error in errors:
                print(f"  • {error}")
    
    sys.exit(0 if is_valid else 1)


@cli.command()
@click.option('--skills-dir', type=click.Path(),
              default='.claude/skills',
              help='Directory containing skills')
def audit(skills_dir: str):
    """Audit all skills in directory"""
    
    skills_path = Path(skills_dir)
    
    if not skills_path.exists():
        console.print(f"[red]Error: {skills_path} not found[/red]") if RICH_AVAILABLE else print(f"Error: {skills_path} not found")
        sys.exit(1)
    
    # Find all SKILL.md files
    skill_files = list(skills_path.glob('*/SKILL.md'))
    
    if not skill_files:
        console.print(f"[yellow]No skills found in {skills_path}[/yellow]") if RICH_AVAILABLE else print(f"No skills found in {skills_path}")
        sys.exit(0)
    
    validator = SkillValidator()
    results = []
    
    for skill_file in skill_files:
        is_valid, errors, warnings, info = validator.validate_skill_file(skill_file)
        results.append((skill_file, is_valid, len(errors), len(warnings)))
    
    if RICH_AVAILABLE:
        # Create summary table
        table = Table(title=f"Skills Audit ({len(skill_files)} skills)", box=box.ROUNDED)
        table.add_column("Skill", style="bold")
        table.add_column("Status")
        table.add_column("Errors", justify="right")
        table.add_column("Warnings", justify="right")
        
        for skill_file, is_valid, error_count, warning_count in results:
            status = "[green]✓[/green]" if is_valid else "[red]✗[/red]"
            table.add_row(
                skill_file.parent.name,
                status,
                str(error_count) if error_count > 0 else "",
                str(warning_count) if warning_count > 0 else ""
            )
        
        console.print(table)
        
        # Summary
        valid_count = sum(1 for _, is_valid, _, _ in results if is_valid)
        console.print(f"\n[bold]{valid_count}/{len(skill_files)} skills valid[/bold]")
    else:
        print(f"\nSkills Audit ({len(skill_files)} skills)")
        print("=" * 60)
        
        for skill_file, is_valid, error_count, warning_count in results:
            status = "✓" if is_valid else "✗"
            print(f"{status} {skill_file.parent.name} - Errors: {error_count}, Warnings: {warning_count}")
        
        valid_count = sum(1 for _, is_valid, _, _ in results if is_valid)
        print(f"\n{valid_count}/{len(skill_files)} skills valid")


def main():
    """Main entry point"""
    cli()


if __name__ == '__main__':
    main()
