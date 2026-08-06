# Agent design

Fill this in BEFORE you write any code. This is the "plain language" design
the assessment asks for — write it like you're explaining it to a colleague,
not like a technical spec.

## The operation, in one paragraph
(What's the human process you're replacing? What comes in, what goes out?)

## Agents

### Agent 1: [name, e.g. "Classifier"]
- **What it does:** (one sentence)
- **What it's given:** (the exact input it receives)
- **How it thinks:** (the reasoning it applies — reference policy rules,
  criteria, etc. Plain language, e.g. "checks the request date against the
  purchase date to see if it's within 30 days, then matches the stated
  reason against the policy categories")
- **What it hands off:** (exact output, and to whom)

### Agent 2: [name]
- **What it does:**
- **What it's given:**
- **How it thinks:**
- **What it hands off:**

### Agent 3: [name] (add more sections if you have more agents)

## Handoff diagram (plain text is fine)
```
Input -> Agent 1 -> Agent 2 -> Agent 3 -> Output
```

## Human-in-the-loop rule
(Where does a human get pulled in, and why? What triggers it?)

## Why this many agents, not more or fewer
(One or two sentences. This is the part that shows you thought about it —
e.g. "Combined classify+decide into one agent because they both just need
the policy rules and the request; splitting them added a handoff with no
real benefit. Kept the reply-drafting separate because its job — writing in
Loopline's tone — is a genuinely different skill from applying policy.")
