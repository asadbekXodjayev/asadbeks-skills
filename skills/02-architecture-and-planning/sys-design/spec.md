# SYS-DESIGN GRAPH SUITE — FROZEN SPECIFICATION (v3)

v3 changes (2026-07-01): merged the reasoning discipline of forward
system-design practice into this reverse/documentation skill. Added the
§ANALYSIS evidence-gated reasoning layer (per-component role / trade-off /
failure-mode / scaling-ceiling, all derived from code — never invented), the
§PROVIDER MAP (self-hosted → cloud managed-service equivalents, only for
detected clouds), a "Managed Equivalent" column on the FILE 0 tech table,
a "Trade-offs & Failure Modes" block in the FILE 2 side panel, and a
CAPACITY & SCALE NOTES section in the final summary. The §DATA CONTRACT is a
backward-compatible superset: all v2 fields are retained and the schema tag
stays "sys-design/v2" so existing ingest tools keep working; the new fields
are optional and additive.

v2 changes (2026-06-05): hand-placed coordinates and center-to-center elbow
paths are ABOLISHED. All graph layout is computed at page load by ELK.js
(§LAYOUT ENGINE). Pan/drag canvases are replaced by scrollable containers
with fixed zoom steps. Every page embeds its data as canonical JSON
(§DATA CONTRACT) so external tools can ingest graphs without parsing SVG.

This spec is the single source of truth for the `/sys-design` skill.
Every invocation must produce output that follows it exactly. Do not
restyle, reorder, or "improve" anything. Where this spec and personal
taste disagree, this spec wins.

Analyze the entire codebase thoroughly before generating anything.
Read every source file, config, README, manifest, docker-compose,
.env.example, and any documentation. Accuracy is mandatory.

Create a folder called `graph-<app_name>/` in the project root if it does not
exist, where `<app_name>` is the exact name of the project root folder
(e.g. project `spotify-app` → folder `graph-spotify-app/`). Never name the
folder plain `graphs/`. Output exactly four files, generated in this order:
  graph-<app_name>/index.html
  graph-<app_name>/file-architecture.html
  graph-<app_name>/system-design.html
  graph-<app_name>/flow-graph.html

---

## §TOKENS — frozen design tokens (use these literal values everywhere)

COLORS:
  page background:        #fafafa
  panel/card background:  #ffffff
  node fill:              #cde4f5      node border: #7aaecc (1px)
  firewall/appliance:     #b8d0e8 fill, darker border
  edge line:              #444         stroke-width 1.5px
  error path / error fill:#8b1a1a      (white label text on fills)
  accent / start-end fill:#2a6099      (white label text)
  edge label text:        #555         (mono 9-10px, white bg, 1px padding)
  node label text:        #333         (11-12px sans)
  secondary label:        #666 italic
  zone border:            #aaa dashed 1px; zone fill rgba(0,0,0,0.02)
  zone label:             #666, 13px, small caps, top-left
  generated-file fill:    #f5f5f5      generated-file text: #999
  nav border-bottom:      1px solid #ddd
  timestamp text:         #999, 11px

TYPOGRAPHY:
  UI/labels/prose: IBM Plex Sans (Google Fonts CDN)
  Paths/code/ports/identifiers: IBM Plex Mono (Google Fonts CDN)
  SVG text elements set font-family explicitly.
  No system fonts. No Arial. No Helvetica.

FILE-TYPE TAG PALETTE (frozen — same hex every run, shown in legend):
  TS   #2a6099   JS   #b08c2a   PY   #3a7a4a   CS   #6a4a8a
  CPP  #8a4a4a   H    #b8763a   SQL  #4a7a8a   YML  #7a6a3a
  JSON #5a7a3a   ENV  #888888   MD   #4a6a8a   CFG  #777777
  RESX #9a7a5a   TXT  #999999   HTML #a05a2a   CSS  #2a7a9a
  Any other extension: #7a7a7a with its uppercase 2-4 char abbreviation.

NAVIGATION BAR (identical on all four pages):
  Fixed top. Background #ffffff, bottom border 1px solid #ddd.
  Left: project name, 14px, semibold.
  Center links in this exact order: Overview | File Architecture | System Design | Flow Graph.
  Active page link: underlined, color #2a6099.
  Right: "Generated [ISO 8601 timestamp]" — same timestamp on all four pages.

---

## DIAGRAM STYLE — enforced across all diagrams

Style of professional enterprise/Cisco network topology documentation:
clean white or very light gray background, precise orthogonal (right-angle)
connector lines, labeled links, grouped elements inside bordered zone
regions, hardware-style node representations.

NODES:
  - Each node is an SVG group composed of:
      Rectangular device body, rounded corners radius 4px.
      6-8 thin evenly spaced horizontal lines across the face (port array),
      drawn at 25% opacity BEHIND the text so the label stays legible.
      A small port indicator rectangle at the right edge.
      Device label rendered INSIDE the node body, vertically centered
      (sans, 12-13px, #333; optional second line mono 10-11px, #666 italic).
      Never place labels below or outside the node rect.
  - Size: TEXT-FIRST. Node width = measured text width (canvas measureText,
    IBM Plex Sans 13px line 1 / IBM Plex Mono 11px line 2, whichever wider)
    + 32px horizontal padding; min 120px. Height: 44px (one line) / 58px
    (two lines). Labels longer than 30 chars wrap to 2 lines and the node
    grows; text is NEVER truncated or shrunk below 30 chars.
  - Flat and precise: no drop shadows, no gradients.

EDGES:
  - Strictly orthogonal: render EXACTLY the bend points returned by ELK
    (§LAYOUT ENGINE). Never draw a straight line between node centers;
    never invent your own elbow path.
  - #444, stroke-width 1.5px. Arrowheads: small filled triangle markers.
    Bidirectional (request/response): arrowheads both ends.
    Unidirectional (fire-and-forget): arrowhead at destination only.
  - Link labels: declared as ELK edge labels (with measured width/height)
    so ELK reserves space for them. Render at the position ELK assigns,
    mono 9-10px, #555, on a rounded white pill sized from the same
    measureText + 2px padding.
    Content: protocol/mechanism + port if determinable + medium/format.

ZONES:
  - 1px dashed #aaa border, rgba(0,0,0,0.02) fill, small-caps 13px #666
    label at top-left.

LAYOUT:
  - Computed by ELK.js at page load — see §LAYOUT ENGINE. Never hand-place
    x/y coordinates in the generated file.
  - Strict top-to-bottom hierarchy; external/upstream at top.
  - The SVG gets explicit width/height from the ELK layout result + 60px
    padding and sits inside a normal scrollable container (overflow:auto,
    both axes). NO drag-to-pan canvas, NO wheel-zoom with custom mouse math.
  - Zoom: a fixed control with 75% / 100% / 125% / Fit-width buttons,
    implemented as CSS transform scale on a wrapper whose container size is
    adjusted so native scrolling keeps working at every zoom level.
  - Every node reachable by at least one edge. Orphan nodes are an error.

---

## §LAYOUT ENGINE — ELK.js (mandatory for every diagram in every file)

The generated HTML NEVER contains hand-placed node coordinates or
hand-routed edge paths. Instead, each page embeds its graph as data
(§DATA CONTRACT) and computes the layout in the browser at load time with
ELK.js. This is what guarantees zero collisions — arrows can never cross
text, titles, labels, or nodes because ELK routes edges around node boxes
and reserves space for every label it is told about.

LIBRARY: elkjs bundled build from CDN:
  <script src="https://cdn.jsdelivr.net/npm/elkjs@0.9.3/lib/elk.bundled.js"></script>
  (jsdelivr is the one permitted exception to the cdnjs-only rule.)

FROZEN ELK CONFIG (identical every run — do not tune per project):
  algorithm:                                    org.eclipse.elk.layered
  elk.direction:                                DOWN
    EXCEPTION — file-architecture.html uses    RIGHT
    (tree depth becomes columns and files stack vertically, so large trees
     scroll vertically as a document instead of growing thousands of px wide)
  elk.spacing.nodeNode:                         40
  elk.layered.spacing.nodeNodeBetweenLayers:    70
  elk.edgeRouting:                              ORTHOGONAL
  elk.layered.edgeLabels.sideSelection:         ALWAYS_DOWN
  elk.layered.considerModelOrder.strategy:      NODES_AND_EDGES
  elk.spacing.edgeLabel:                        6
  elk.spacing.edgeNode:                         24
  System-design page additionally:
    elk.partitioning.activate:                  true
    elk.separateConnectedComponents:            false
    each node's elk.partitioning.partition =    its zone index (0-4)
    (zones are then drawn as bands around the laid-out partitions;
     separateConnectedComponents MUST be false — ELK packs disconnected
     components independently, which silently breaks partition ordering
     and makes zone bands overlap)
  File-architecture page: the tree's parent→child edges are the ELK edges;
  same config with elk.direction=RIGHT, no partitioning.

PIPELINE (same on every page):
  1. Read the graph JSON from the §DATA CONTRACT block.
  2. MEASURE every label with CanvasRenderingContext2D.measureText using
     the exact fonts (IBM Plex Sans 13px titles, IBM Plex Mono 11px
     sublabels / edge labels). Wait for document.fonts.ready first.
  3. Build the ELK graph: node width/height from the measured text
     (§DIAGRAM STYLE NODES sizing), every edge label passed as an ELK
     label with its measured width/height so space is reserved.
  4. await elk.layout(graph).
  5. Render SVG strictly from the result: node rects at ELK positions,
     edge paths through ELK's bendPoints (never node-center to
     node-center), edge-label pills at ELK's label positions.
  6. Size the SVG to the layout's width/height + 60px padding; place it in
     the scrollable container.

DRAW ORDER (fixed z-stack, bottom to top):
      zone fills → zone borders → edges → label background pills →
      node bodies → all text. Text is always the topmost layer.

OVERLAYS: legends, side panels, buttons, and tab bars live OUTSIDE the
diagram's drawing extents (fixed overlay corners with their own white
background) and must not cover any node or edge.

VERIFICATION PASS (required before reporting completion): open each file
(or reason through the rendered output) and confirm: no edge crosses a
node, no label touches a node or another label, all text fits inside its
node with ≥8px horizontal padding. If ELK output ever violates this, the
config above was not passed correctly — fix the config, never hand-patch
coordinates.

---

## §DATA CONTRACT — canonical embedded JSON (mandatory, frozen schema)

Every generated page embeds its complete graph data in ONE block:
  <script type="application/json" id="graph-data"> ... </script>
The page's own renderer reads THIS block (single source of truth — no
second copy of the data in JS variables), and external tools (e.g. the
AppGraph hub's `npm run ingest`) parse it without touching SVG or JS.
Field names are frozen exactly as written below; omit optional fields
rather than writing null. No x/y coordinates anywhere — layout is ELK's job.

index.html:
  { "schema": "sys-design/v2", "kind": "meta",
    "app": { "name", "stackLine", "generatedAt", "description" },
    "tech": [ { "component", "technology", "version", "source",
                "managed"?: { "aws"?, "gcp"?, "azure"? } } ] }
    // "managed" present only for clouds actually detected (§PROVIDER MAP);
    // omit entirely for self-hosted-only projects.

file-architecture.html:
  { "schema": "sys-design/v2", "kind": "file-architecture",
    "nodes": [ { "id", "label", "dir"?: true, "entry"?: true,
                 "test"?: true, "gen"?: true, "tag"?: "TS",
                 "meta"?: { "role", "imp", "exp", "lines", "rev" } } ],
    "edges": [ { "source", "target" } ] }       // parent → child

system-design.html:
  { "schema": "sys-design/v2", "kind": "system-design",
    "zones": [ { "id", "label" } ],             // frozen zone order
    "nodes": [ { "id", "label", "tech"?, "zone",
                 "shape"?: "lb"|"db"|"cache"|"external"|"queue"|"standard",
                 "inferred"?: true,
                 "detail"?: { "files"[], "config"[], "env"[], "version"? },
                 "analysis"?: { "role"?, "worsens"?, "failureMode"?,
                                "ceiling"?, "evidence"? } } ],
    // "analysis" per §ANALYSIS: every field optional, each backed by code
    // evidence or omitted (never guessed). Present for app/data-tier nodes,
    // brokers, caches, and external dependencies.
    "edges": [ { "source", "target", "label", "bidirectional"?: true } ],
    "footnotes": [ "string" ] }

flow-graph.html:
  { "schema": "sys-design/v2", "kind": "flow-graph",
    "flows": [ { "id", "name",
      "nodes": [ { "id", "label", "sub"?,      // sub = file path, mono
                   "kind": "process"|"decision"|"startEnd"|"external"|
                           "error"|"data" } ],
      "edges": [ { "source", "target", "label"?,
                   "kind"?: "happy"|"error"|"data" } ],
      "steps": [ { "num", "fn", "file", "role" } ] } ] }

---

## FILE 0 — graph-<app_name>/index.html — Project Overview Hub

HEADER: project name (from manifest/README/project file) large centered;
subtitle: primary language, framework, version if found; ISO 8601 timestamp
small, muted.

ARCHITECTURE OVERVIEW DIAGRAM (inline SVG, min 900x400px), style per above.
Detect project type and draw the high-level runtime topology:
  Web app:        Browser → proxy/LB → app server(s) → DB(s)/cache(s).
  Microservices:  each service a node; gateway if detected; shared infra
                  zone at bottom.
  Desktop/CLI/library: Entry point → core modules (one node each) → output
                  targets / stores.
  Data pipeline:  Source(s) → ingestion → transform(s) → sink(s).
Label nodes with actual technology names from config/code. Label every edge
with protocol, call type, or data format. Zones group nodes by tier.

TECHNOLOGY TABLE: horizontal rules only. Columns:
Component | Technology | Version | Source of Detection | Managed Equivalent.
One row per significant dependency; sorted by component category.
The "Managed Equivalent" cell maps each self-hosted technology to its cloud
managed-service counterpart per §PROVIDER MAP — but ONLY for the cloud(s)
actually detected in the codebase (IaC, cloud SDK import, or cloud env). If
no cloud is detected, the cell reads "self-hosted"; never guess a vendor.

NAVIGATION ROW: three cards (File Architecture | System Design | Flow Graph),
one-sentence description each. White bg, 1px solid #ddd, 8px radius, no shadow.

---

## FILE 1 — graph-<app_name>/file-architecture.html — File System Architecture

Scrollable SVG tree in the network-diagram style, laid out by ELK
(§LAYOUT ENGINE) from the §DATA CONTRACT block.

TREE:
  - Root at top center; children fanned below parents, orthogonal connectors.
  - File and directory node sizes are text-first (§DIAGRAM STYLE NODES);
    directories get a double top border (folder cue).
  - File type tag: 28x14px rectangle at top-right corner, frozen palette
    color (§TOKENS), 2-4 char uppercase abbreviation.
  - Entry point files: filled accent circle (r=4) at top-left corner.
  - Test files: dashed border. Generated/compiled: #f5f5f5 fill, #999 text.

CONNECTORS: orthogonal only — leave parent bottom-center, drop vertically,
reach child top-center.

INTERACTIONS:
  - Click directory: collapse/expand descendants.
  - Click file: right side panel (300px slide-in) showing: full path (mono);
    file type + inferred role (Route Handler, Data Model, UI Component,
    Controller, Service, Utility, Configuration, Test Suite, Build Script,
    Type Declaration, Schema, Documentation, Static Asset, Environment
    Template); detected imports; detected exports; approximate line count;
    reverse dependencies (files importing this one).
  - Search field: matching nodes get yellow outline; others dim to 20%
    opacity; first match scrolled into view (scrollIntoView).
  - Zoom control: 75% / 100% / 125% / Fit-width buttons (§DIAGRAM STYLE
    LAYOUT). Scrolling is browser-native; no drag pan, no wheel zoom.

LEGEND: top-right of canvas — tag colors, entry-point marker, test indicator,
generated indicator.

---

## FILE 2 — graph-<app_name>/system-design.html — System Architecture Diagram

A precise network-topology diagram (NOT a flowchart, NOT a bubble diagram).

COMPONENT DETECTION — identify every distinct runtime component:
web/app servers, gateways, databases, caches, brokers/queues, auth services
or credential stores, external APIs, CDNs/static servers, workers/timers/cron,
client types, infrastructure (LB, proxy, runtime/VM).

ZONES — every component in exactly one tier, stacked in this frozen order:
  Zone 1 — External / Client
  Zone 2 — Edge
  Zone 3 — Application
  Zone 4 — Data
  Zone 5 — External Services

Desktop/CLI mapping (frozen):
  Zone 1: human user / calling process
  Zone 2: language runtime + app shell (CLR, CPython, JVM, message loop)
  Zone 3: forms/modules/services/timers
  Zone 4: data files, embedded DBs, in-memory stores
  Zone 5: OS services (GDI+, Tk/Tcl, Win32, filesystem APIs)

NODE RENDERING: hardware style per §DIAGRAM STYLE. Label line 1: component
name; line 2: technology (smaller, italic, #666). Special shapes:
  LB/proxy/dispatcher: two parallel horizontal lines across the top third.
  Database/persistent store: double bottom border.
  Cache/in-memory: dotted fill via SVG pattern.
  External/third-party: dashed border.
  Broker/queue: small parallelogram offset inside the rectangle.

EDGES: orthogonal; every edge labeled with protocol/mechanism (+ port only
if real, e.g. "HTTPS :443", "PostgreSQL :5432" — for non-networked apps use
"in-proc call", "File I/O", ".NET event", etc.). Bidirectional = both
arrowheads.

INTERACTION: click node → side panel (implementing files, config keys, env
vars, in/out connections, detected version, PLUS a "Trade-offs & Failure
Modes" block from the node's §ANALYSIS record: role / what it worsens /
failure mode under stress / scaling ceiling, each line carrying its code
evidence; the Managed Equivalent from §PROVIDER MAP when a cloud is
detected); click edge → tooltip; "Export as SVG" button top-right; zoom
buttons + native scroll (no pan/drag). The Trade-offs block only renders the
§ANALYSIS fields that have evidence — absent fields are hidden, not blanked.

CONFIDENCE: verified components solid border; inferred components dashed
border. Footnote list below the diagram enumerates every inferred component
with its specific evidence (file path, line pattern, import name), and every
component whose §ANALYSIS surfaced a single point of failure or a hard
scaling ceiling, with the evidence backing that call.

---

## FILE 3 — graph-<app_name>/flow-graph.html — Application Flow Diagrams

Hand-crafted SVG only. No Mermaid.

FLOW DETECTION — the five most operationally significant flows, in this
frozen priority order:
  1. startup / initialization sequence
  2. authentication
  3. primary data write path
  4. primary data read path
  5. error and recovery path
If one is absent, substitute the next most significant flow present and say so.

NODE SHAPES:
  Process step:   rectangle (network-node style); line 1 function/method
                  name, line 2 file path in smaller mono.
  Decision:       diamond, labeled with the condition; branch edges labeled
                  "true"/"false" or the specific outcome.
  Start/End:      stadium shape, fill #2a6099, white label.
  External call:  dashed-border rectangle.
  Error state:    #8b1a1a fill, white label.
  Data object:    parallelogram, labeled with structure name/type.

EDGES: orthogonal, arrowhead at destination. Happy path solid #444; error
path solid #8b1a1a; data-flow edges dashed #666. Labels where data or
conditions change hands.

LAYOUT: top-to-bottom sequential; decision branches fork left-to-right;
error paths fork RIGHT and terminate in an error state; cross-cutting
concerns (middleware, auth checks, logging) as a separate LEFT column
connected by dashed horizontal lines.

UI WRAPPER: horizontal tab bar (one tab per flow: title-case name + step
count). Below each diagram a table: Step Number | Function Name | File Path
| Role in Flow. "View SVG Source" toggle revealing raw SVG in a scrollable
pre block. Zoom buttons + native scroll per flow (no pan/drag).

---

## §ANALYSIS — evidence-gated reasoning layer (v3)

Merged from the reasoning discipline of forward system-design practice, but
bound to the same accuracy contract as the rest of this spec: every claim is
DERIVED FROM CODE, never invented. Because each claim maps to the frozen
rubric below and cites a concrete artifact, the same codebase always yields
the same analysis — determinism is preserved (§DETERMINISM rule 10).

Produce an §ANALYSIS record for every Zone-3 (Application) and Zone-4 (Data)
component, and for any broker/queue, cache, or external dependency. Each
record has five fields; every field is independently OPTIONAL — OMIT a field
when the code gives no evidence for it (never guess to fill it):

  role        — what this component does in the system, from its type,
                position, and the edges into/out of it.
  worsens     — the cost it introduces: an added latency hop, extra
                operational surface, tighter coupling, or weakened
                consistency. From the COMPONENT RUBRIC, specialised to what
                the code actually shows.
  failureMode — how it behaves under stress or on failure. From the RUBRIC,
                but only the rows the evidence supports.
  ceiling     — the scaling ceiling / breaking point, taken from detected
                config (single instance, pool size, replica count, rate
                limit) or *[unresolved]* when no number is present in code.
  evidence    — the concrete artifact behind the above: a file path, config
                key, import name, or a stated ABSENCE (e.g. "no replica block
                in docker-compose.yml", "no retry/timeout in the API client").

COMPONENT RUBRIC (frozen — detected component type → candidate failure mode
+ ceiling signal; include a row only when the evidence fits):

  Relational DB, single node   SPOF; write ceiling ~1k QPS/node; lock
                               contention on hot rows. Signal: replica/
                               cluster config absent.
  Relational DB, replicated    replication lag → stale reads; failover gap.
                               Signal: read-replica config present.
  Key-value / cache            cache stampede on expiry; eviction under
                               memory pressure; cold-start miss storm.
                               Signal: maxmemory / TTL / eviction policy key.
  Sharded store                hot shard; cross-shard query cost; resharding
                               risk. Signal: shard / partition key present.
  Message broker / queue       unbounded backlog with no DLQ; at-least-once
                               duplicate delivery; consumer lag. Signal:
                               DLQ / ack / prefetch config present or absent.
  Stateless app server, 1 inst SPOF; no horizontal headroom. Signal: single
                               service instance, no LB upstream.
  Stateless app server, N inst needs shared session/state store; depends on
                               LB health checks. Signal: replicas + LB.
  Load balancer / gateway      SPOF if single; misrouting on stale health.
  External / third-party API   rate limits, timeouts, vendor outage = hard
                               dependency. Signal: no retry / circuit-breaker
                               / timeout in the client code.
  Worker / cron / timer        missed-tick pile-up; overlapping runs. Signal:
                               concurrency / lock config present or absent.

This layer feeds three surfaces only: the FILE 2 node side panel, the FILE 2
footnotes, and the FINAL SUMMARY (ARCHITECTURAL FINDINGS + CAPACITY & SCALE
NOTES). It is NEVER rendered as invented prose — a rubric row with no code
evidence simply does not appear.

---

## §PROVIDER MAP — self-hosted → managed-service mapping (v3)

Feeds the FILE 0 technology table ("Managed Equivalent" column) and the FILE 2
node side panel. Apply a mapping ONLY for a cloud actually detected in the
codebase — evidence being IaC (Terraform / CloudFormation / Pulumi / ARM /
Bicep), a cloud SDK import (boto3, @aws-sdk, google-cloud-*, @azure/*), or a
cloud-specific env var / endpoint. If no cloud is detected, the value is
"self-hosted". Never assume a vendor. If two clouds are detected, list only
the detected clouds' mappings.

FROZEN MAP (self-hosted tech → AWS | GCP | Azure):
  PostgreSQL / MySQL     RDS / Aurora        | Cloud SQL / AlloyDB   | Azure Database
  Redis / Memcached      ElastiCache         | Memorystore           | Azure Cache for Redis
  Kafka                  MSK                 | Pub/Sub (or self)     | Event Hubs
  RabbitMQ / SQS-like    SQS / Amazon MQ     | Pub/Sub / Cloud Tasks | Service Bus
  S3-style blob store    S3                  | Cloud Storage         | Blob Storage
  Elasticsearch/OpenS.   OpenSearch          | (self-hosted on GCE)  | Azure AI Search
  Nginx / reverse proxy  ALB / NLB           | Cloud Load Balancing  | Azure LB / App Gateway
  Cron / scheduler       EventBridge Sched.  | Cloud Scheduler       | Logic Apps / Timer
  Container orchestration ECS / EKS / Fargate | GKE / Cloud Run       | AKS / Container Apps
  Serverless function    Lambda              | Cloud Functions / Run | Azure Functions

Any technology not in this table: write "self-hosted", unless the code names a
specific managed product, in which case use that exact product name and cite
the source file as evidence.

---

## §DETERMINISM — invariants that make every run identical

1. File generation order: index → file-architecture → system-design → flow-graph.
2. Nav link order, zone order, flow priority order: as frozen above.
3. All tokens from §TOKENS verbatim; legend always top-right; side panels
   always 300px from the right; Export button always top-right.
4. One timestamp per run, identical across all four pages.
5. Same codebase in, same structure out: node and edge declaration order in
   the §DATA CONTRACT block follows source-file declaration order, then
   alphabetical as tiebreaker — combined with ELK's considerModelOrder this
   makes layout deterministic.
6. Skip-list for analysis: .venv, node_modules, bin, obj, Debug, Release,
   x64, .vs, .idea, .git, __pycache__, dist, build, coverage.
7. Empty/scaffold projects: document honestly; runtime nodes drawn dashed
   with *[unresolved]* labels; never fabricate an application.
8. §LAYOUT ENGINE is non-negotiable on every diagram: layout always comes
   from ELK with the frozen config; hand-placed coordinates or hand-routed
   edge paths anywhere in a generated file are a defect. No edge may cross
   any text/label/title/node and no text may overlap any element — run the
   verification pass before reporting completion.
9. §DATA CONTRACT block present and schema-exact in every file; the page's
   renderer reads it as its single data source.
10. §ANALYSIS is rule-derived, not free-form: the same codebase yields the
    same role / trade-off / failure-mode / ceiling text because every claim
    maps to the frozen COMPONENT RUBRIC and cites concrete evidence. No claim
    without evidence; unknown → omit the field (never guess). Provider
    mappings come only from §PROVIDER MAP and only for detected clouds.

## GLOBAL REQUIREMENTS

ACCURACY: no placeholder/example/template content anywhere. Every label,
name, path, port, and protocol must come from the actual codebase, configs,
or manifests. Unknown → *[unresolved]* in italics. Never invent values.

TECHNICAL: pure HTML/CSS/JS; no build tools or frameworks; external libs
from cdnjs.cloudflare.com only (fonts via Google Fonts CDN; elkjs via
jsdelivr per §LAYOUT ENGINE — the single permitted exception); no vis.js,
no Mermaid; fully functional offline after CDN cache; graphs in scrollable
containers with fixed zoom steps (§DIAGRAM STYLE LAYOUT) — never drag-pan
or custom wheel-zoom math; semantic HTML (nav, main, section, aside,
figure, figcaption, table).

## FINAL SUMMARY OUTPUT (returned in chat, not written into the files)

  FILES GENERATED
  ---------------
  [table: filename | file size estimate | node count | edge count]

  ARCHITECTURAL FINDINGS
  ----------------------
  [five numbered observations in formal technical prose, one to three
  sentences each, based solely on what was found in the codebase. Where the
  evidence supports it, each finding follows the §ANALYSIS frame: what the
  current architecture solves, what it worsens or couples, and its breaking
  point / scaling ceiling. No speculation beyond the code.]

  CAPACITY & SCALE NOTES
  ----------------------
  [quantitative observations derived ONLY from detected configuration —
  connection-pool sizes, worker/replica counts, rate limits, cache TTLs,
  batch sizes, single-vs-clustered instances. For each: the value, its
  source file, and what it implies for scale. OMIT this whole section if the
  codebase exposes no such numbers — never invent figures.]

  UNRESOLVED ITEMS
  ----------------
  [every component, connection, or flow step that could not be verified
  from the codebase, with the reason it could not be resolved]
