## Markdown documentation

Do not add, run, or require automated checks of the repository's Markdown documentation, including its formatting, links, contents, and consistency with code. Review documentation changes by reading them. Test executable behavior, including Markdown input or output where the product supports it.

## Verifying MCoder

Edit the project through `mcoder.mp`. The plugin and marketplaces are generated.
Keep the workflow call and `mukade_ref` on the same Mukade commit. Before a release
make sure the commit is available upstream. Follow `factory/docs/project-store.md#store-lab`
in that checkout. After intake or harmonization, trace each changed output to
its consumer and check a nearby request that should take a different path.

From this store, set `MUKADE_ROOT` to the absolute path of `factory/` in that Mukade checkout and `work` to a new temporary directory.

```sh
export MUKADE_ROOT PYTHONPATH="$MUKADE_ROOT" MUKADE_PROJECT="$work/project"
export STORE_PROJECT_SHA256="$(sha256sum "mcoder.mp" | cut -d' ' -f1)"
python -m mukade project verify mcoder.mp --build-info
python -m mukade project unpack mcoder.mp --out "$MUKADE_PROJECT"
python -m mukade.store_lab "$MUKADE_PROJECT" --store . --report "$work/lab.json"
```

Keep the native routes in `native-workflows.json` separate from the packaged coordinator. Resolve the references in `native-sources.json` against the installed profile by skill name and original content. Leave the entire route pending if a step is missing. Never run commands or hooks during preview.

This replays the carried release. CI also compares a new packaged build and
sets `MURO_BUILD` for store tests. Review `uncovered_intents` and `graph_only`.
Author each intent, repeated step and conditional need. Keep replay, blind
selection, activation and live-host evidence separate.

Keep review-only, repair and test-writing requests distinct. For swallowed exceptions, prove the regression test detects the failure and the fix restores the expected behavior. Preserve alternative test-first orders.

## Check context and intent boundaries

Use the unpacked project and the pinned Mukade factory.
Keep the store's pinned build and its result separate until the workflow is
updated. From this store, with its `factory/` on PYTHONPATH, run

```sh
python -m mukade eval design --manifest "$MUKADE_PROJECT/sources.json" --cases .github/context-cases.json
python -m mukade eval check --manifest "$MUKADE_PROJECT/sources.json" --cases .github/context-cases.json
python -m mukade eval prepare --context --manifest "$MUKADE_PROJECT/sources.json" --cases .github/context-cases.json
python -m mukade review --adversarial --manifest "$MUKADE_PROJECT/sources.json"
```

Check the scope in Ponytail's skill description as well as its rules file.
An audit, a read-only review and a dependency recommendation all inherit
the method. A general project audit alone gives no evidence of a particular
language or hidden error. Compare the original Zanch request with the expanded
request that names three passes. Check the first reply, risk disclosure,
follow-ups and stop behavior. Treat equality of the reviewed policy hash as
a change detector. Re-read all marked scope lines before changing the hash.

Run the paired trials once alone and once beside MPilot with both folded
and unfolded skills. Record the original's activation setup and distinguish
default installation from an enabled session method. Verify native IDE loading
directly. A CLI adapter or an offline lab cannot establish it.
