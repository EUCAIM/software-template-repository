# FEM Schemas v3 (task / bundle / workflow / filled_params)

Three definition types and one answer, one direction of flow:

    FEMTask ──> FEMBundle ──> FEMWorkflow ──> [web form] ──> filled_params ──> orchestrator

Definitions (task, bundle, workflow) are immutable and version-controlled.
The web form is generated from the workflow and produces `filled_params`; the
orchestrator merges filled_params + definitions at run time. Nothing ever
rewrites a definition file.

## The core rules

**One input mechanism.** `arguments` no longer exists at any layer. Every
CLI parameter is an `input` with `hidden` (form visibility) and `source`
(`user` | `connection`).

**Value resolution order** (first match wins):

    filled_params value > workflow default > bundle default > task default

**required / default.** `required: true` means a value must exist when the
form is sent. A default pre-fills the form; if the user deletes it,
validation fails. `default: null` means "no default at this level" and falls
through to the next one. In filled_params, an input that is left out takes its
default; an explicit `null` is a value the user deleted.

**Expressions** — exactly one mechanism remains: `$(inputs.<id>)`
interpolation inside `outputBinding.glob`
(e.g. `round_$(inputs.num_rounds)_weights.joblib`). There is no runtime
injection and no `valueFrom` on inputs: everything that varies per node or
per dataset (dataset ids, client names, ...) is a normal input declared
`scope: per_node` at the workflow layer (and scattered by the bundle) and filled
through the form. The form may pre-fill convenience values (e.g. client names
defaulting to `<site alias>-<n>`) — that is UX, not schema.

**Implicit promotion.** Task inputs/outputs not captured by a bundle's
`shared_inputs`/`shared_outputs` are automatically exposed on the bundle as
`<task_id>.<input_id>`, hidden ones included (so a connection can reach
them). Workflow input `targets` may reference either a shared input id or a
promoted name.

**Requirements.** A task's `requirements` is a map keyed by requirement name
(`DockerRequirement`, `env_vars`, `volumes`, `ResourceRequirement`, ...), not a
list. It is never filled in by the form: the orchestrator copies it, as it is,
into every copy of the task in the plan, including keys the schema does not
list.

**Ids.** Definitions declare `id`; the API stores and returns it as `_id`.

**Placement lives above bundles.** Bundles declare shape (mode, roles,
multiplicity with `min`/`max`, counting copies); the workflow declares symbolic
site slots (`kind: single | group`, replacing the old `[+]`); filled_params
binds the slots to concrete sites.

**Scope.** Workflow inputs are `scope: global` (one field, one value
everywhere) or `scope: per_node` (one field per site selected in the targeted
slot; `{site: value}`).

**Several values on one node.** An argument (a dataset, or anything else) can
have several values on one node in two ways, and they are declared explicitly:

| Declared as | Where | On a node with 2 values |
|---|---|---|
| array type: `FilePath[]` | the task input | 1 execution, gets the whole list |
| `scatter: [dataset_dir]` | the task's entry in the bundle | 2 executions, one value each |

As in CWL, the task only describes one execution; `scatter` belongs to the step,
which here is the bundle. The same task can be scattered in one bundle and not
in another. A list for an input that is neither is an error.

`scatterMethod` says how several scattered inputs combine, with CWL's names:

- `dotproduct` (default): by position. On each node they need the same number of
  values, and copy `n` gets the n-th value of each.
- `flat_crossproduct`: one copy per combination; the first input of `scatter`
  varies slowest. At most 100 copies per node.

An input that is not scattered has the
same value in all the copies. A scattered input that is left out uses its
default in all of them.

**Copies.** In the plan every task is copied once per node, and once per
scattered value on that node. Each copy is one execution on one node, with its
final values, and has an `id`, `<task_id>.<site>.<n>`, unique within its bundle.
`task_id` is the original task: bundle `dependencies` and workflow `connections`
refer to it and so to all its copies. Outputs belong to a copy; each copy must
write different file names until the FEM-client can keep them apart.

**Several files into one execution.** A tool can take them as a repeated argument
(`File[]`: `-i a -i b`) or a separated list (`File[]` with `itemSeparator: ","`:
`-i a,b`). Both work with `delivery: gather`.

**Types.** `string | int | float | boolean | File | FilePath | DirPath`, or an
array of one of them (`string[]`, `File[]`, `FilePath[]`, ...). Values are never
converted. Files come in two kinds, depending on who moves the content:

| Type | As an input | As an output |
|---|---|---|
| `File` | uploaded in the web form, copied to the node by the orchestrator | downloaded from the node to the orchestrator |
| `FilePath` | a file already on the node (e.g. a dataset); only its path travels | stays on the node; only its path is reported |
| `DirPath` | the same, for a directory on the node | the same, for a directory |

A `FilePath`/`DirPath` means nothing on another node, so a connection can only hand
one on to a task on the same site; to move a file between sites it must be a
`File`. The two kinds never mix (`FilePath` can't feed `File`, nor the other way
round). A global `File` input is one upload copied to every node; a per-node one
is one upload per site. A `FilePath`/`DirPath` input is usually `scope: per_node`.
Before planning, the orchestrator checks that every default is valid for its
type and constraints, that every target exists, and that the types of the
workflow, bundle and task levels fit together. Then it checks every value.

**Multi-instance outputs (`collect`).** A workflow output sourcing from a
multiplicity-multiple task has N files. `collect` is mandatory in that case
(and forbidden otherwise): `array` (File[], instantiation order) or `zip`
(single archive built by the orchestrator, one folder per copy — so
provenance is preserved inside the archive).

**Multi-instance connections (`delivery`).** For `type: file` connections,
`delivery` defines how N source files map onto M target instances:
`matched` (default — between copies on the same site; valid only when producer
and consumer roles bind to the same slot, validator-enforced), `gather` (all N
files to one target copy; receiving input must be an array, e.g. `File[]`),
`broadcast` (one file from a single-instance source copied to all targets).

On each site, `matched` follows the number of producing (N) and consuming (M)
copies: N = M pairs them by position; M = 1 hands all N files to that copy; N = 1
hands the file to every copy (a per-node check feeding per-dataset copies);
anything else is an error.

**Links.** A connection is declared between bundles; the plan resolves every
`file` connection into `links` between copies:
`{from: [copy id, ...], output: <task output>, to: copy id, input: <task input>}`.
`exit` and `status` connections have none: they apply to all copies (`policy`).

**Connections** between bundles: `type: exit | status | file`, with
`policy: all | any` (default `all`: every instance must satisfy the
condition or the workflow fails). `file` connections must land on an input
declared with `source: connection`.

## How the form is built (the round trip)

Only workflow `inputs` can be filled. A bundle or task input the workflow does
not list always takes its default; if it is required and has none, planning
does not fail but the tool will, at run time.

1. Web app loads the FEMWorkflow, plus referenced bundles/tasks to resolve
   defaults and constraints.
2. It renders site pickers for every `execution_sites` slot with
   `selection: user`, respecting `kind`/`min`/`max`.
3. It renders one field per non-hidden workflow input. `constraints.enum`
   becomes a dropdown, `min`/`max` become numeric bounds, `doc` is help text,
   the resolved default pre-fills the field. A `File` input is an upload
   field; a `FilePath`/`DirPath` input is a path on the node.
4. For `scope: per_node` inputs, it renders one field per selected site of
   the targeted slot (fields appear/disappear as the user (de)selects sites).
   Each parameter from `get_workflow_params()` lists in `execution_sites` the
   slots its tasks run on, so the form knows which sites to ask for; each slot
   lists in `bundles` the bundles bound to it.
   A scattered input (`multiple: true`) is a list of fields instead of one;
   the datasets on offer come from the dataset catalogue.
5. Submit emits filled_params. The orchestrator validates it (required
   values present, types and constraints respected, per-node coverage
   complete, site and copy counts within bounds)
   and resolves everything down to concrete CLI invocations.

## Changes in v3

- `scatter` / `scatterMethod` on a bundle's tasks; tasks are copied per node and
  per scattered value.
- `filled_params` replaces the FEMSubmission document (`filledparams.schema`).
- `File[]`, `int[]`, `float[]` and `boolean[]` types. (A `record` type was
  drafted and dropped: its fields were really separate arguments of the tool.)
- `Directory` replaced by `FilePath` and `DirPath` (on the node, only the path
  travels); `File` now means moved by the orchestrator (uploaded in the form,
  downloaded as an output). `gather` fills an array (`File[]`), no longer a
  folder; `FilePath`/`DirPath` connections only between copies on the same site.
- `get_workflow_params()`: every parameter lists the `execution_sites` slots its
  tasks run on, and every slot the `bundles` bound to it.
- New examples (`examples_new/`): Workflow1 (SimpleTask1 on N nodes, gathered
  into SimpleTask2 on one node) and Workflow2 (SimpleTask3 on N nodes, reports
  collected as a zip).
- Multiplicity counts copies instead of sites; new optional `max_per_site` on the
  task: whether a tool can run several times on a node depends on the tool.
- A site is listed only once per slot.
- `delivery: matched` defined for sites with several copies; `collect: zip` uses
  one folder per copy, named after its id, instead of one per site.
- Type checks across workflow, bundle and task definitions, and on values.
- FLcore: `data_id` is `string[]`; one client per node combines its datasets.
- New example: federated-unbalance (one runner per node + gather). Changes vs
  the deployed definitions: `site_bindings` by role; `dataset_dir` is a per-node
  `DirPath` and `json_file` a plain input with a default; `output_dir` listed as a
  workflow input; the aggregator's `runner_jsons` is `File[]` with
  `source: connection`; bundle modes are `distributed` and `standalone`
  (`federated` needs a server and a client in the same bundle).
- Task `requirements` is a map keyed by requirement name, as the deployed
  definitions already store it. `DockerRequirement` gained the optional
  `dockerRepository`, `dockerImage` and `dockerTag`; `EnvVarRequirement` and
  `InitialWorkDirRequirement` are replaced by `env_vars` ({NAME: value}) and
  `volumes` ([{host_path, container_path}], `:ro` for read-only), as the deployed
  definitions store them. Argument values are paths inside the container.
- Validated: a hidden task input needs a default or `source: connection`; a
  workflow output needs `collect` if and only if its source task has
  multiplicity `multiple`.

## Changes vs the previous drafts (v1, v2)

- `arguments` removed everywhere; `hidden` + `source` added to inputs.
- `required`/`default` moved out of `inputBinding`; `inputBinding` keeps only
  `position`, `prefix`, `separate`, plus new `itemSeparator` for arrays.
- `constraints` (enum/min/max/pattern) added for form generation.
- `default: None` -> `null`.
- `Shared-inputs` -> `shared_inputs` (snake_case everywhere); every list item
  has an explicit `id:`/`task_id:` key (previous drafts were invalid YAML).
- Bundle `execution_sites` removed; workflow `execution_sites` are symbolic
  slots; `[+]` notation replaced by `kind: group` + user selection.
- `dependency` -> `dependencies: [{type: status|exit, value, from, to: []}]`;
  `time` dropped, `from` mandatory. FLcore clients wait for server RUNNING.
- Connections gained `policy: all|any` and `status` type; `outpit_file`
  fixed; the file connection now targets a real `stats` input on the client.
- Bundle multiplicity gained `min`/`max` (federated clients: min 1).
- Fixed FLcore bundle targets for `balanced`/`n_estimators` (were `task`).
- `aggregation` (merge_nested | merge_flattened | pick_first) replaced by
  `collect: array | zip` on workflow outputs and
  `delivery: matched | gather | broadcast` on file connections; pick_first
  dropped (no meaningful use case).
- Workflow's duplicated `inputs` block (with `inputBinding`) removed —
  bindings exist only at task level.
- New `FEMSubmission` class: the only artifact the form produces (replaced
  by `filled_params` in v3).

## Known FLcore quirks kept on purpose

- `balanced` is a string ("True"/"False"), not a boolean.
- `num_clients` and `n_features` are explicit user inputs even though they
  are derivable (number of client copies; length of `train_labels`). The form
  could later auto-fill them, but the schema does not fight the tool.
- Model-specific knobs (`penalty`, `solver`, `l1_ratio`, `n_estimators`,
  `dropout_p`, `T`) are always passed; FLcore ignores the irrelevant ones.
  A future `applies_when` field could drive conditional form visibility.
