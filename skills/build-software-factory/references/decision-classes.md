# Judgement calls and authority gates

Phases meet two different kinds of open question. Treating both as reasons to stop
and ask blocks unattended runs: nobody answers, and the next prompt or slash
command is not consent. Every phase guide therefore separates them.

## Judgement calls: decide, record, continue

A judgement call is an in-scope choice that the brief, acceptance, policy and
existing records already bound. Examples:

- splitting scope into tasks, or sequencing them;
- deciding which acceptance criteria the factory can prove before merge and which
  are handed to a named owner as post-action or external checks (for example a
  production-only check or a third-party console report), with the stage rationale
  intake and plan already require;
- check and test design: fixtures, assertions, which existing tests cover a diff;
- noting that a record which only another run mode produces (for example a
  headless JSON result in an interactive run) was not produced;
- choosing between in-scope options with comparable risk and cost.

Choose the option most consistent with the brief, acceptance and policy. Record
each decision with its reason, and the alternative not taken where useful, under a
**Decisions** heading, then continue. A decision does not need a question first.

Where the heading goes:

- Plan, Build, Verify and Release: the task's handoff copy (the copied
  worker-handoff.md outside the factory).
- Intake, which runs before any task handoff exists, and Learn, which has no task:
  the phase's returned handoff. Plan copies Intake's decisions into each affected
  task's handoff.
- Pull request: whoever opens it repeats the carried Decisions list in its body,
  so a reviewer sees every call the run made.

A judgement call never:

- records a check as PASSED, WAIVED or NOT APPLICABLE without the evidence or
  explicit operator choice those statuses already require;
- makes a required row optional or narrows acceptance; acceptance changes keep
  their reviewed synchronized update;
- widens authority, budget, data boundary or tool enablement.

So a required row that this run mode cannot produce stays NOT RUN with its reason.
Finish the remaining in-scope work, then hand off the waiver as the one owner
decision left; do not stop the phase early to ask about it.

## Authority gates: stop as before

These still stop, with evidence and the smallest needed decision, exactly as
policy.md says:

- spend or attempts beyond the agreed time, cost or retry limit;
- merge, approve, mark ready, deploy, install, publish, or change labels or
  issue state;
- crossing the data boundary, credentials, provisioning or permission changes;
- the kill switch or a paused intake;
- waiving or re-scoping a required check, or any other action that policy.md and
  recorded standing authority do not already cover;
- every other stop condition in policy.md, such as unresolved required evidence or
  the requested outcome;
- every approval or owner question a phase guide names explicitly, for example
  Intake's done-video trigger choice, Plan's high-risk critic verdicts for the
  decision owner, and approval immediately before narration.

Stopping at an authority gate means not taking that action. Complete and record
the work the phase can do within authority, then report BLOCKED with the single
decision needed.

## Same behaviour in every mode

Apply the same classification interactive and unattended. An operator who is
present may still override any recorded decision; until they do, the recorded
decision stands. If you cannot tell which class a question belongs to, treat it as
an authority gate.
