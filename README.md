# Denetim Checklist

A plugin-based audit and checklist system for software development workflows.

## Overview

Denetim Checklist provides structured workflows for auditing, reviewing, and improving code quality. Each plugin defines a complete workflow with decision trees, phases, checklists, and remediation steps.

## Project Structure

```
denetim-checklist/
├── core/                    # Core plugin system
│   └── plugin-schema.json   # JSON schema for plugins
├── plugins/                 # Audit plugins
│   ├── swiftui-performance-audit.json   # Machine-readable plugin
│   └── swiftui-performance-audit.md     # Human-readable checklist
├── references/              # Reference documentation
│   ├── optimizing-swiftui-performance-instruments.md
│   ├── understanding-improving-swiftui-performance.md
│   ├── understanding-hangs-in-your-app.md
│   └── demystify-swiftui-performance-wwdc23.md
└── templates/               # Templates for new plugins
```

## Available Plugins

### SwiftUI View Performance Audit

Audit SwiftUI view performance end-to-end, from instrumentation and baselining to root-cause analysis and concrete remediation steps.

**Features:**
- Workflow decision tree for different starting points
- Code-first review with focus areas
- Profiling guidance with Instruments
- Analysis and diagnosis framework
- Targeted remediation steps
- Verification process

**Common issues detected:**
- View invalidation storms
- Unstable identity in lists
- Heavy work in view body
- Layout thrash
- Large images without downsampling
- Over-animated hierarchies

[View Plugin](plugins/swiftui-performance-audit.md)

## Plugin System

### Schema

Plugins follow the JSON schema defined in `core/plugin-schema.json`. Each plugin includes:

- **Workflow**: Decision tree and phased approach
- **Phases**: Structured steps with checklists
- **Code Smells**: Common anti-patterns with fixes
- **References**: Documentation links
- **Outputs**: Expected deliverables

### Creating a New Plugin

1. Copy an existing plugin as a template
2. Modify the workflow phases for your audit type
3. Define relevant code smells and fixes
4. Add reference documentation
5. Validate against `core/plugin-schema.json`

## Usage

### As a Checklist

Use the markdown version of plugins (`*.md`) as interactive checklists during code reviews or audits.

### As Configuration

Use the JSON version of plugins (`*.json`) for integration with tooling or automation.

### Workflow

1. **Decision Tree**: Determine starting point based on available information
2. **Collect**: Gather required code, data, or symptoms
3. **Analyze**: Review against focus areas and code smells
4. **Remediate**: Apply targeted fixes
5. **Verify**: Confirm improvements with metrics

## References

The `references/` directory contains documentation for:

- Performance profiling techniques
- Framework-specific best practices
- Tool usage guides
- WWDC session summaries

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add or improve plugins
4. Submit a pull request

## License

MIT License
