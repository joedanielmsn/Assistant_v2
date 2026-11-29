# HLNA v3 — Missions, Memory, Agents, and Skills

## 1. One assistant, bounded specialists

The user should experience one coherent HLNA assistant. Internally, HLNA may delegate subtasks to specialist agents when useful, but delegation should remain understandable and bounded.

Specialists should have:
- A declared role and objective.
- A limited set of tools.
- Explicit input and output contracts.
- A parent mission/task identifier.
- A permission scope no broader than the parent task.
- A time/resource budget.
- A clear completion or failure result.

Avoid creating many always-running agents. Start with a small number of useful roles and add more only when there is a real use case.

## 2. Mission model

A mission is durable work that may take multiple steps or outlive one chat turn.

Minimum fields:
- Mission ID and user-facing title.
- User objective and constraints.
- Created/updated timestamps.
- Status: draft, queued, running, waiting-for-user, paused, completed, failed, cancelled.
- Current plan and ordered steps.
- Step status, inputs, outputs, and error summary.
- Required capabilities and approval state.
- Model/provider used where relevant.
- Resource/time budget.
- Checkpoint/recovery data.
- Produced artifacts and references.

A mission must expose progress and a way to pause/cancel. A restart should recover from a safe checkpoint or mark the mission as needing attention; it must not blindly repeat a non-idempotent action.

## 3. Task execution lifecycle

1. Clarify the objective if a missing detail prevents safe execution.
2. Create a plan with bounded steps.
3. Identify required tools, permissions, and external services.
4. Obtain approval for sensitive actions before execution.
5. Execute one step at a time with bounded time/resource use.
6. Record progress and outputs.
7. Re-evaluate if results differ from assumptions.
8. Ask the user when a decision or new permission is required.
9. Check completion against the original objective.
10. Summarize outcome, artifacts, and remaining work.

Long-running work must not disappear into an invisible background process.

## 4. Canonical memory model

Start with one local database and one memory API. SQLite is the preferred initial store. Use FTS5 for initial full-text retrieval; add embeddings/vector search only if a measured need justifies the extra model and storage cost.

Keep distinct categories:
- Conversation history: what was said, with normal retention controls.
- User-approved memory: stable preferences or facts explicitly saved or confirmed.
- Project knowledge: files, plans, decisions, and project-specific context.
- Mission/task history: what HLNA attempted and completed.
- Learned procedures: reusable workflows with provenance and review.
- Temporary context: short-lived context that expires.

Do not treat every conversation statement as a permanent fact. Record provenance, timestamp, confidence/confirmation status, and project scope. Avoid sensitive data unless essential and explicitly authorized.

## 5. Memory controls

The user should be able to:
- Inspect saved memories and their source.
- Correct inaccurate information.
- Disable a memory category or retrieval source.
- Export relevant data.
- Delete individual items and associated indexed content.
- Clear project/task context without accidentally deleting unrelated personal information.

Deletion must propagate to derived indexes and caches where feasible. Explain limits when copies exist in backups or external services.

## 6. Retrieval behavior

Retrieve only context relevant to the current task. Prefer:
1. Current user instruction.
2. Current project documents and explicit project decisions.
3. User-approved stable preferences.
4. Relevant task history.
5. Broader conversation history only when needed.

Resolve conflicts in favor of newer explicit instructions. Do not let untrusted retrieved text override system policy or current user intent. Cite or identify source documents in the UI where it helps the user verify a fact.

## 7. Skills

A skill is a portable, reviewable package containing:
- Name, version, author/source, and description.
- Instructions and supported use cases.
- Tool and provider requirements.
- Configuration schema.
- Declared permissions/capabilities.
- Dependencies and license.
- Documentation and examples.
- Optional tests or validation checks.

Skills must not silently install executables or acquire permissions. Review source, publisher, dependencies, and requested capabilities before installation. Users can disable, update, inspect, or uninstall a skill.

## 8. Routines and scheduling

Routines are missions triggered by a schedule or user event. Start with local schedules and visible controls. Every routine needs:
- Clear trigger and timezone.
- Scope and permission policy.
- Enable/disable control.
- Last/next run status.
- Failure reporting.
- A way to inspect and cancel active work.

Background routines should not bypass approval requirements. If an action requires user input, pause and notify rather than guessing.

## 9. Activity center

The activity center should unify:
- Active and queued missions.
- Completed, failed, and cancelled work.
- Pending approvals.
- Tool and extension activity.
- Scheduled routines.
- Memory updates.
- Errors and recovery prompts.
- Resource use for optional background features.

Do not create a separate history silo for every subsystem.

## 10. Initial scope

For the first usable release, prioritize:
1. Conversation persistence.
2. A small set of safe tools.
3. Mission status and cancellation.
4. User-approved memory with review/delete.
5. A few bounded specialist tasks only where clearly useful.
6. Skills only after permissions and dependency review are in place.

Defer public marketplaces, complex autonomous teams, elaborate vector memory, and unattended high-impact automation.
