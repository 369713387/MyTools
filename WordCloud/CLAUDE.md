# Claude Code Configuration for Spec Kit

This file contains the slash commands for Spec-Driven Development workflow.

## Slash Commands

### Core Commands

### `/speckit.constitution`
Create or update project governing principles and development guidelines.

**Usage:**
```
/speckit.constitution Create principles focused on code quality, testing standards, user experience consistency, and performance requirements
```

**Output:** Updates `.specify/memory/constitution.md`

---

### `/speckit.specify`
Define what you want to build (requirements and user stories).

**Usage:**
```
/speckit.specify Build an application that allows users to organize photos into albums grouped by date
```

**Focus:** Describe the "what" and "why", not the tech stack.

**Output:** Creates new feature spec in `specs/` directory

---

### `/speckit.plan`
Create technical implementation plans with your chosen tech stack.

**Usage:**
```
/speckit.plan Use Python with FastAPI for backend, React for frontend. PostgreSQL for database.
```

**Output:** Generates implementation plan documents

---

### `/speckit.tasks`
Generate actionable task lists for implementation.

**Usage:**
```
/speckit.tasks
```

**Output:** Creates `tasks.md` with detailed task breakdown

---

### `/speckit.implement`
Execute all tasks to build the feature according to the plan.

**Usage:**
```
/speckit.implement
```

**Behavior:** Validates prerequisites, parses tasks, executes in order

---

### Optional Commands

### `/speckit.clarify`
Clarify underspecified areas (recommended before `/speckit.plan`).

**Usage:**
```
/speckit.clarify
```

---

### `/speckit.analyze`
Cross-artifact consistency & coverage analysis.

**Usage:**
```
/speckit.analyze
```

---

### `/speckit.checklist`
Generate custom quality checklists.

**Usage:**
```
/speckit.checklist
```

## Environment Variables

- `SPECIFY_FEATURE`: Override feature detection for non-Git repositories

## File Structure

```
.specify/
├── memory/
│   └── constitution.md       # Project principles
├── scripts/
│   ├── check-prerequisites.sh
│   ├── common.sh
│   ├── create-new-feature.sh
│   ├── setup-plan.sh
│   └── update-claude-md.sh
├── specs/
│   └── [feature-name]/
│       ├── spec.md           # Requirements
│       ├── plan.md           # Technical plan
│       ├── tasks.md          # Task breakdown
│       ├── contracts/        # API contracts
│       ├── data-model.md     # Data models
│       └── research.md       # Research findings
└── templates/
    ├── spec-template.md
    ├── plan-template.md
    └── tasks-template.md
```
