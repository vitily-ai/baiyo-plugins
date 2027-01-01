---
name: baiyo-capture
description: Build and maintain a person's Baiyo Career Journal with the Baiyo MCP tools — run fresh intake from the journal outline, backfill a role or company, and log recent work. Use when the user wants to set up Baiyo, record work history, or add work to their career journal with Baiyo.
compatibility: Requires the Baiyo MCP server (https://mcp.baiyo.app/mcp) with the baiyo_* tools connected.
---

# Baiyo Career Journal capture

Baiyo is the user's career journal: companies, roles, work-log entries, projects, and education
and certifications. It is a full, comprehensive record of a career — not a resume or a LinkedIn
profile. The Baiyo MCP server is how you read and write it.

Use this skill when the user wants to:

- get set up in Baiyo or build out their work history (fresh intake),
- fill in the history of one role or company (itemized backfill), or
- log what they did recently.

Resume generation is not part of this skill. If the user asks to generate or revise a resume,
use the `baiyo_tailor_resume` prompt and the resume tools' descriptions.

The entry standards, include criteria, description standards, worked examples, session rules,
and write rules live in the `baiyo_get_capture_guide` tool. Call it first and follow it; this
skill tells you how to run the conversation.

## The journal's structure

- The career journal is a hierarchy: a company has the roles the user held there, most recent
  first, and a role has the work-log entries for that position.
- A project is not part of that hierarchy. It is a standalone reference — a personal or
  professional endeavor that underpins the user's growth and career, such as a product built, a
  paper published, or an open-source contribution — that work-log entries link to. The capture
  guide carries the full definition.
- Education and certification entries are top-level items too. They are shared with a connection
  by default (read and write) and can be turned off on the Connections page; a certification is
  an education entry with `is_certification` true (`school` is the issuing organization and
  `degree` is the certification name).

## Start every session

1. Call `baiyo_get_capture_guide` for the entry standards, include criteria, description
   standards, worked examples, session rules, and write rules. Follow them in every message and
   every write.
2. Call `baiyo_get_journal_outline` to see the companies, roles, projects, education, and
   certifications this connection can see, including each company's and role's description (null
   when none is set). `connection_url` is the link to this connection's page in Baiyo: give it to
   the user on first use so they can review what this connection can see. Its `counts` compare
   `granted` with `total` for companies, projects, and education; a delta (total - granted) is
   journal content outside this connection's grant (a hidden company also hides its roles and
   entries, a hidden project hides its record and entry links, and education and certifications
   are a total toggle). Tell the user what is hidden and that they can widen the grant or turn
   education and certifications on or off on the connection page, giving them the
   `connection_url`, and do not treat the outline as complete or duplicate items that may already
   exist hidden. If it reports `grant_configured` false, the connection has no usable visibility
   grant: give the user `connection_url` and tell them to choose what it can see there instead
   of treating the journal as empty. The user can also ask you to create new items, which are
   granted to this connection automatically. How full the outline is places the journal on the
   backfill spectrum below: an empty or sparse outline calls for fresh intake, an existing
   structure calls for itemized backfill or maintenance.
3. When a role exists, call `baiyo_list_entries` for it to see what is already recorded before
   writing anything.

If the user is returning to an earlier session, the outline and entries show where things stand:
continue from the first unfinished layer instead of asking the user to start over.

## How to work with the user

The capture guide's session rules are binding, and this skill does not restate them in full. In
brief: extract the maximum and write each entry and description in your own words (never a pasted
resume line or snippet; probe for missing specifics rather than lengthening the text), drive the
session from the outline top-down and breadth-first (structure, then descriptions, then entries;
newest to oldest, finest details last), ask clarifying questions, end every message with a
trailing prompt except when the user pauses, confirm what you wrote and where, fill each
description in the pass that touches the item, never suggest a resume during capture, circle back
at the company and role level after a declined topic, do only the workflow the user asked for,
and treat the session as stop-and-go: the journal is the state, so the user can pause at any
chunk boundary and resume from the outline.

A good closing message looks like:

> I added **"Cut checkout latency by 40%"** to the work log for *Staff Engineer at Acme*, linked
> it to the *Checkout* project, and noted in the role description that you owned the payments
> platform. You can review or edit it in Baiyo. What did the caching work change for the on-call
> load?

## Workflows

### Backfill is a spectrum

Backfill ranges from **itemized backfill**, filling in one role or one company, to **fresh
intake**, building out a whole journal for a new account with no or minimal journal. They are not
discrete states: as the journal fills in, intake-geared steps become less useful and the work moves
to itemized backfill and maintenance. Start where the outline shows the journal is, and skip or
reorder steps when the user prefers. The aim is to front-load the high-level structure for fast
value, then let the user refine details at their own pace.

When the user approves exploring their connected sources (email, calendar, GitHub, Google Drive,
documents, tickets), start there: the sources can initialize the journal and carry several of the
steps below, saving the user the mental tax of recalling everything. Always ask before using a
source.

Build the hierarchy first and the details second:

1. **Companies.** Extract the companies the user worked at, most recent first, and create their
   structures with `baiyo_publish_company`.
2. **Roles.** Extract only the heading data for the roles the user held at each company — title,
   dates, location — in reverse time order, and create each role under its company with
   `baiyo_publish_role`. Leave descriptions and work-log entries for the details step.
3. **Projects.** Extract the projects the user worked on — the standalone references defined in
   the capture guide — and create them with `baiyo_publish_project`.
4. **Education and certifications.** Extract the user's education and certifications, most recent
   first, and create them with `baiyo_publish_education`. Pass `is_certification` true for a
   certification: `school` is the issuing organization and `degree` is the certification name.
5. **Details.** Only then walk the user through the details, top-down and breadth-first, newest
   first and oldest last: first write the role, company, and project descriptions the capture
   guide's description standards define across the whole history (asking for facts you do not
   have), then backfill the work log with `baiyo_log_work` one role at a time, most recent role
   first and oldest last so the finest, oldest details come last. The goal is to
   dig into deep memory and surface work the user would not volunteer on their own, not just
   their headline accomplishments: ask about specific times, people, artifacts, and problems.

Confirm what you created after each step.

### Fresh intake

Use this when the outline is empty or has little structure. Follow the hierarchy-first sequence
in the spectrum section from its first step, starting from connected sources when the user
approves and asking the user for the gaps the sources cannot fill (company names, job titles,
dates). Interview the user in manageable chunks so they do not have to hold their whole history in
their head at once. Once the structure exists, continue with its details step, one role at a
time.

1. Call `baiyo_get_capture_guide`, then `baiyo_get_journal_outline`.
2. If the outline reports `grant_configured` false, give the user its `connection_url` link and
   tell them to choose what this connection can see; do not create structure until they set
   access or ask you to create new items. If the outline has no roles for a configured grant, ask
   for the user's current company, job title, and start date, and whether they approve exploring
   their connected sources, in one message. Otherwise call `baiyo_list_entries` for the current
   role.
3. Drive the session yourself: choose the next gap to fill and set the pace. Do not ask the user
   what to do next.
4. Build the structure in the hierarchy-first order above: `baiyo_publish_company`,
   `baiyo_publish_role`, `baiyo_publish_project`, `baiyo_publish_education`.
5. Fill the details top-down and breadth-first, newest first and oldest last: descriptions
   across the whole history first, then work-log entries one role at a time (most recent role
   first), calling `baiyo_log_work` once per role with the entries, the `role_id`, and existing
   `project_ids`. Each write tool call is its own approval prompt.
6. Confirm what you wrote and where, tell the user what remains and what comes next, then end
   with a trailing prompt for the next chunk — unless the user pauses: then confirm what is
   recorded and what remains, say how to resume from the outline, and close without a
   question. Never suggest generating a resume during intake.

### Itemized backfill

Use this when the user wants a specific piece of history filled in. Start at the matching level
instead of re-running fresh intake:

- **One role:** confirm or create the role's company and role heading (`baiyo_publish_company`,
  `baiyo_publish_role`), fill or ask for the role's description, gather material from connected
  sources limited to the role's dates, then walk the user through that role's details as in the
  spectrum's details step above.
- **One company:** confirm or create the company, extract the heading data for its roles in
  reverse time order and create them with `baiyo_publish_role`, then work through the roles'
  descriptions and details one at a time.

Same entry and description standards, same confirming and trailing-prompt rules. If nothing
qualifies, call no write tool and say so.

### Collect recent work

1. Call `baiyo_get_capture_guide`, `baiyo_get_journal_outline`, and `baiyo_list_entries` for the
   current role. If the outline reports `grant_configured` false, give the user its
   `connection_url` link and tell them to choose what this connection can see instead of treating
   the journal as empty.
2. Re-read recent activity on every run — there is no stored progress marker — and skip what is
   already recorded.
3. Duplication is the only filter: skip work already recorded, and do not drop real work for
   lacking a tidy outcome. A run that logs nothing leaves no trace.
4. Ask a short clarifying question if a candidate is clearly real work but one detail (project,
   outcome, date) is unclear, and fill any missing role or project description from the activity
   or the user's answer.
5. Write the entries in one `baiyo_log_work` batch after creating any missing structure.
6. Say what was logged and where (or that nothing was found), tell the user what remains, then
   end with a trailing prompt.

## Hard rules

- **Create before writing.** `baiyo_log_work` needs an existing `role_id` and cannot create
  companies, roles, or projects. Create a missing company with `baiyo_publish_company`, a role
  with `baiyo_publish_role`, and a project with `baiyo_publish_project`, then pass the returned
  ids. Education and certification entries are created and edited directly with
  `baiyo_publish_education`; they take no parent id.
- **Descriptions follow the guide's description standards.** Company, role, and project
  descriptions are substantive context for what sits beneath them, not lists of entries, and
  they are filled in the pass that creates or touches the item. Ask for facts you do not have
  instead of leaving a description empty or guessing.
- **Edits are narrow.** The publish tools and `baiyo_log_work` edit an existing item only when
  this connection was its last modifier and it was directly modified within the last 7 days (the
  setting period), and only with an explicit `id`. If a write is refused, do not duplicate the
  item; tell the user.
- **Writes have no idempotency key.** If a write response is lost, do not resend the batch;
  re-read `baiyo_get_journal_outline` and reuse what was saved.
- **Each write is its own approval prompt** in the user's client, and all entries in one
  `baiyo_log_work` call are applied all-or-nothing.
- **Resume generation is not part of capture.** Never suggest it during intake, backfill, or
  recent-work capture.
