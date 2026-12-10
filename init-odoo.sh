#!/bin/bash
set -euo pipefail

# Ensure Python exceptions are visible (no output buffering)
export PYTHONUNBUFFERED=1

# Logging helper
log() {
  echo "[$(date -u +"%Y-%m-%d %H:%M:%S UTC")] $*"
}

# Run odoo commands with error capture (set -e would hide the traceback).
# Mirror output to /var/lib/odoo/upgrade.log so it survives container restart.
UPGRADE_LOG=/var/lib/odoo/upgrade.log

# Report an odoo failure: dump context, optionally hold the pod for debugging,
# then exit. Split out so a caller that can self-heal (see the upgrade block) may
# attempt recovery before deciding the failure is terminal.
handle_odoo_failure() {
  local rc="$1"; shift
  log "ERROR: odoo command failed with exit code $rc" | tee -a "$UPGRADE_LOG"
  log "Command was: odoo $*" | tee -a "$UPGRADE_LOG"
  log "Last 50 lines of upgrade log:" | tee -a "$UPGRADE_LOG"
  tail -50 "$UPGRADE_LOG" || true
  if [ "$rc" -eq 137 ] || [ "$rc" -eq 255 ]; then
    log "Checking dmesg for OOM..."
    dmesg 2>/dev/null | tail -20 || true
  fi
  if [ "${TVBO_KEEP_ALIVE_ON_FAIL:-0}" = "1" ]; then
    log "TVBO_KEEP_ALIVE_ON_FAIL=1 set; holding the pod alive."
    log "This cluster has no kubectl access, so re-emit the failure to STDOUT every"
    log "5 min — that is the only place the cause is visible."
    while true; do
      log "================ TVBO DEPLOY FAILED — POD HELD ================"
      log "odoo command failed (exit $rc): odoo $*"
      log "Last 40 lines of the upgrade log follow:"
      tail -40 "$UPGRADE_LOG" 2>/dev/null || true
      log "=============================================================="
      sleep 300
    done
  fi
  exit "$rc"
}

# Run odoo, tee output to the persistent log, and RETURN its exit code without
# exiting. ODOO_LOG_LEVEL, when set, overrides the per-command --log-level; when
# unset each caller's explicit --log-level applies (no forced debug default —
# that was making "info" upgrades emit full DEBUG output).
run_odoo_soft() {
  set +e
  odoo "$@" ${ODOO_LOG_LEVEL:+--log-level="$ODOO_LOG_LEVEL"} 2>&1 | tee -a "$UPGRADE_LOG"
  local rc=${PIPESTATUS[0]}
  set -e
  return "$rc"
}

# Run odoo; on failure report + (optionally hold) + exit. For steps that have
# nothing to recover.
run_odoo() {
  local rc=0
  run_odoo_soft "$@" || rc=$?
  [ "$rc" -eq 0 ] || handle_odoo_failure "$rc" "$*"
}

# Self-heal the known "stale Many2many _rel table" upgrade abort. When a slot's
# m2m relation is regenerated with different join columns, the old _rel table
# survives and Odoo aborts adding the FK on a column that no longer exists:
#   bad query: ... ALTER TABLE "<rel>" ADD FOREIGN KEY ("<col>") ...
#   ERROR: column "<col>" referenced in foreign key constraint does not exist
# reconcile_schema's m2m pass should catch this from the model source, but it
# can miss inherited/relation-less m2m. As a backstop we pull the offending
# table straight from the failed upgrade log and drop it (Odoo recreates it with
# the right columns; link rows are repopulated on ingest). Only *_rel tables are
# ever dropped, never a real entity table. Returns 0 iff something was dropped.
drop_stale_m2m_from_log() {
  local logfile="$1" tables t dropped=0
  tables=$(grep -B1 'referenced in foreign key constraint does not exist' "$logfile" 2>/dev/null \
    | grep -oE 'ALTER TABLE "[a-z0-9_]+_rel"' \
    | sed -E 's/.*"([a-z0-9_]+)".*/\1/' | sort -u) || true
  [ -n "$tables" ] || return 1
  for t in $tables; do
    log "↻ m2m self-heal: dropping stale relation table '$t' (Odoo will recreate it)"
    if psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
        -c "DROP TABLE IF EXISTS \"$t\" CASCADE;" >> "$UPGRADE_LOG" 2>&1; then
      dropped=1
    else
      log "⚠ m2m self-heal: failed to drop '$t'"
    fi
  done
  [ "$dropped" = "1" ]
}

# Version-independent schema reconciler (scripts/reconcile_schema.py).
#   $1 = phase: "pre"  (before -u tvbo) renames/stashes/drops conflicting columns;
#               "post" (after  -u tvbo) re-links stashed enum text to FK ids.
# Bridges schema shape changes that arrive on a follow-latest rebuild without a
# module version bump (Odoo's version-gated migrations would not run for those).
# Non-fatal: on failure we log and continue, which is no worse than skipping it.
reconcile_schema() {
  local phase="$1"
  local recon="${TVBO_RECONCILE_PY:-/opt/tvbo/reconcile_schema.py}"
  local models_dir="/mnt/extra-addons/tvbo/models"
  if [ ! -f "$recon" ]; then
    log "⚠ reconcile_schema.py not found at $recon; skipping $phase bridges"
    return 0
  fi
  log "Schema reconcile ($phase)..."
  set +e
  python3 "$recon" --phase "$phase" \
    --db-host "$DB_HOST" --db-user "$DB_USER" --db-password "$DB_PASSWORD" \
    --db-name "$DB_NAME" --models-dir "$models_dir" 2>&1 | tee -a "$UPGRADE_LOG"
  local rc=${PIPESTATUS[0]}
  set -e
  if [ "$rc" -ne 0 ]; then
    log "⚠ schema reconcile ($phase) exited $rc (non-fatal); continuing"
  else
    log "✓ schema reconcile ($phase) complete"
  fi
}

# Reconcile the building-block records (dynamics, couplings, integrators,
# networks, observations, experiments, …) against the tvbo ground-truth YAML.
#
# These are seeded by the module's post_init_hook (models/ingest.py), but Odoo
# runs post_init_hook ONLY on install (-i), never on upgrade (-u). On a deploy
# (TVBO_UPGRADE=1) the upgrade prunes the legacy XML-seeded records as orphaned
# ir.model.data and nothing re-seeds them, so the KG ends up showing ONLY the
# ontology with zero database items. RESET_DB would fix it but is forbidden in
# prod, so this acts as the version-independent data migration instead — same
# pattern as reconcile_schema(): runs on every deploy, derives from ground truth.
#
# seed_database() is idempotent (skips records that already exist by natural key),
# so running it every deploy is safe: it creates only what is missing, never
# duplicates, and never touches user-created data. It also back-fills records that
# a previous ingestion lost (e.g. after an ingest bug fix) without a DB reset.
# Print a loud, greppable summary of the Knowledge Graph's database state to
# STDOUT (the only log surface on this cluster — no kubectl). Returns 0 when the
# building-block tables are populated, non-zero when the KG would show only the
# ontology. Callers that run under `set -e` MUST use it in a condition or with
# `|| true`.
emit_kg_summary() {
  local phase="${1:-summary}" dyn net intg coup obs exp std verdict short audit
  audit=/var/lib/odoo/tvbo_ingest.log
  count_tbl() { psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -tAc \
    "SELECT count(*) FROM $1" 2>/dev/null | tr -cd '0-9'; }
  dyn=$(count_tbl tvbo_dynamics);   net=$(count_tbl tvbo_network)
  intg=$(count_tbl tvbo_integrator); coup=$(count_tbl tvbo_coupling)
  obs=$(count_tbl tvbo_observation); exp=$(count_tbl tvbo_simulation_experiment)
  std=$(count_tbl tvbo_study)
  dyn=${dyn:-0} net=${net:-0} intg=${intg:-0} coup=${coup:-0} obs=${obs:-0} exp=${exp:-0} std=${std:-0}
  # Authoritative verdict: the per-category completeness (expected vs ingested)
  # that seed_database writes after every reconcile. This catches DEGRADED
  # (e.g. software 0/64, graph_generator 0/9) that a bare dynamics>0 check misses.
  verdict=$(grep "KG_COMPLETENESS:" "$audit" 2>/dev/null | tail -1 | sed -E 's/.*KG_COMPLETENESS: ([A-Z_]+).*/\1/')
  short=$(grep "KG_COMPLETENESS:" "$audit" 2>/dev/null | tail -1 | sed -nE 's/.*short: (.*)$/\1/p')
  [ -n "$verdict" ] || { verdict=KG_OK; [ "$dyn" -eq 0 ] && verdict=KG_EMPTY; }
  log "==================== TVBO KG SUMMARY ($phase) ===================="
  log "  dynamics=$dyn network=$net integrator=$intg coupling=$coup observation=$obs experiment=$exp study=$std"
  log "  VERDICT: $verdict"
  case "$verdict" in
    KG_OK)       log "  ✓ All ground-truth categories fully ingested." ;;
    KG_DEGRADED) log "  ⚠ KG INCOMPLETE vs ground truth — short: ${short:-see tvbo_ingest.log}"
                 log "  ⚠ Serves, but missing records; check tvbo_ingest.log FAILED lines + redeploy." ;;
    KG_EMPTY)    log "  ⚠ Building-block tables are EMPTY — the KG will show ONLY the ontology."
                 log "  ⚠ Look above for 'seed_database' / 'Reconciling building blocks' errors." ;;
    *)           log "  ⚠ Completeness unknown ($verdict)." ;;
  esac
  log "  HTTP check (no kubectl needed): GET /tvbo/api/kg/health"
  log "================================================================="
  # Serviceable (return 0) whenever the building blocks exist — OK or DEGRADED
  # both have data to serve; only a truly EMPTY KG is a hold-the-pod failure.
  [ "$dyn" -gt 0 ]
}

# Non-recoverable `-u tvbo` failure. With no kubectl access a silent hold is
# useless, so: dump the cause to stdout, salvage the schema + re-seed from ground
# truth, and — if the DB is then serviceable — fall through to START THE SERVER
# in DEGRADED mode (a serving pod with a loud banner beats a held pod nobody can
# reach while the old empty pod keeps serving). Only hold if salvage truly fails.
recover_or_serve_or_hold() {
  local rc="$1"
  log "##############################################################"
  log "## TVBO UPGRADE FAILED (exit $rc) — attempting self-heal     ##"
  log "## (no kubectl on this cluster; salvage + serve if possible) ##"
  log "##############################################################"
  log "Last 50 lines of the upgrade log (the root cause):"
  tail -50 "$UPGRADE_LOG" 2>/dev/null || true
  reconcile_schema post || true
  reconcile_building_blocks || true
  if emit_kg_summary "after-failed-upgrade"; then
    log "✓ Database is serviceable despite the failed upgrade; continuing to serve in DEGRADED mode."
    log "  Fix the cause above and redeploy to clear DEGRADED state."
    UPGRADE_DEGRADED=1
    return 0
  fi
  log "✗ KG still empty after salvage — database not serviceable; holding pod."
  handle_odoo_failure "$rc" "-d $DB_NAME -u tvbo (self-heal could not populate the KG)"
}

reconcile_building_blocks() {
  local before after
  before=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -tAc \
    "SELECT count(*) FROM tvbo_dynamics" 2>/dev/null | tr -cd '0-9')
  log "Reconciling building blocks from ground truth (have ${before:-0} dynamics)..."
  set +e
  printf '%s\n' \
    'from odoo.addons.tvbo.models.ingest import seed_database' \
    'seed_database(env)' \
    'env.cr.commit()' \
    | odoo shell -d "$DB_NAME" \
        --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
        --log-level=info 2>&1 | tee -a "$UPGRADE_LOG"
  set -e
  after=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -tAc \
    "SELECT count(*) FROM tvbo_dynamics" 2>/dev/null | tr -cd '0-9')
  if [ -n "$after" ] && [ "$after" -gt 0 ]; then
    log "✓ building blocks reconciled (${before:-0} -> ${after} dynamics; see /var/lib/odoo/tvbo_ingest.log for per-category detail)"
  else
    log "⚠ building-block reconcile produced no dynamics records; see $UPGRADE_LOG and /var/lib/odoo/tvbo_ingest.log"
  fi
  emit_kg_summary "post-seed" || true
}

# Re-import the /docs Markdown from git on every deploy. tvbo_platform_docs seeds
# tvbo.doc.page from a post_init_hook, which Odoo runs on install only — and the
# deploy upgrades tvbo, never its dependencies — so without this a newly added doc
# page never reaches an existing database. import_docs() is a one-way git -> DB
# refresh, so running it every deploy is idempotent.
import_platform_docs() {
  local pages
  log "Importing platform documentation from git..."
  set +e
  printf '%s\n' \
    'print("DOC_PAGES", env["tvbo.doc.page"].import_docs())' \
    'env.cr.commit()' \
    | odoo shell -d "$DB_NAME" --no-http \
        --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
        --log-level=warn 2>&1 | tee -a "$UPGRADE_LOG"
  set -e
  pages=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -tAc \
    "SELECT count(*) FROM tvbo_doc_page" 2>/dev/null | tr -cd '0-9')
  if [ -n "$pages" ] && [ "$pages" -gt 0 ]; then
    log "✓ documentation imported (${pages} page(s))"
  else
    log "⚠ documentation import produced no pages; /docs will be empty"
  fi
}

# Optional addons named in TVBO_EXTRA_MODULES (e.g. tvbo_lab): installed when missing, upgraded on a TVBO_UPGRADE=1 deploy, otherwise skipped without booting Odoo; a failure is logged and never stops the platform.
install_extra_modules() {
  [ -n "${TVBO_EXTRA_MODULES:-}" ] || return 0
  local upgrade=()
  if [ "${TVBO_UPGRADE:-0}" = "1" ]; then
    upgrade=(-u "$TVBO_EXTRA_MODULES")
  elif ! psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -tAc "SELECT 1 FROM unnest(string_to_array('$TVBO_EXTRA_MODULES', ',')) AS wanted(name) WHERE name NOT IN (SELECT name FROM ir_module_module WHERE state = 'installed')" | grep -q 1; then
    return 0
  fi
  log "Installing extra modules: $TVBO_EXTRA_MODULES"
  run_odoo_soft -d "$DB_NAME" -i "$TVBO_EXTRA_MODULES" "${upgrade[@]}" --stop-after-init --without-demo=True \
    --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" --log-level=info \
    || log "⚠ extra modules ($TVBO_EXTRA_MODULES) failed to install (non-fatal); the platform still starts, see $UPGRADE_LOG"
}

# Rotate upgrade log: keep previous as .prev so it survives container restart
mkdir -p "$(dirname "$UPGRADE_LOG")"
if [ -f "$UPGRADE_LOG" ]; then
  mv "$UPGRADE_LOG" "${UPGRADE_LOG}.prev" 2>/dev/null || true
fi
: > "$UPGRADE_LOG" 2>/dev/null || true

# Support both Odoo's standard env vars (HOST, USER, PASSWORD) and DB_* variants
DB_HOST=${HOST:-${DB_HOST:-postgres}}
DB_USER=${USER:-${DB_USER:-odoo}}
DB_PASSWORD=${PASSWORD:-${DB_PASSWORD:-odoo}}
DB_NAME=${DB_NAME:-tvbo}

export PGPASSWORD="$DB_PASSWORD"

# Link the read-only /tmp/tvbo source onto the path and install its declared dependencies, for when its build hook cannot write into the mount.
link_tvbo_source() {
  local site; site="$(python3 -c 'import site; print(site.getusersitepackages())')"
  python3 -c 'import tomllib; print("\n".join(tomllib.load(open("/tmp/tvbo/pyproject.toml", "rb"))["project"]["dependencies"]))' > /tmp/tvbo-requirements.txt || return 1
  pip3 install --break-system-packages -r /tmp/tvbo-requirements.txt > /dev/null 2>&1
  mkdir -p "$site" && echo /tmp/tvbo > "$site/tvbo-source.pth"
  python3 -c "import tvbo" 2>/dev/null
}

# Install tvbo without ever failing the start: keep an importable install, else install the /tmp/tvbo mount editable, else link it, else fall back to PyPI.
if python3 -c "import tvbo" 2>/dev/null; then
  log "✓ tvbo already importable (editable mount)"
elif [ -d "/tmp/tvbo" ] && [ -f "/tmp/tvbo/pyproject.toml" ]; then
  log "Installing tvbo from /tmp/tvbo in editable mode..."
  if pip3 install --break-system-packages --no-build-isolation -e /tmp/tvbo > /dev/null 2>&1; then
    log "✓ tvbo installed in editable mode"
  elif python3 -c "import tvbo" 2>/dev/null; then
    log "✓ tvbo importable despite editable-install error"
  elif link_tvbo_source; then
    log "✓ tvbo linked from the read-only mount with its dependencies"
  else
    log "⚠ tvbo editable install failed and tvbo is not importable"
  fi
else
  log "Installing tvbo from PyPI..."
  pip3 install --break-system-packages tvbo > /dev/null 2>&1 || log "⚠ tvbo PyPI install failed"
  log "✓ tvbo install attempted from PyPI"
fi

# Wait for PostgreSQL to be ready
log "Waiting for PostgreSQL at $DB_HOST..."
until pg_isready -h "$DB_HOST" -U "$DB_USER" -d postgres > /dev/null 2>&1; do
  sleep 2
done
log "✓ PostgreSQL is ready"

# Optional: drop and recreate database from scratch (set RESET_DB=1 in env)
if [ "${RESET_DB:-0}" = "1" ] || [ "${RESET_DB:-false}" = "true" ] || [ "${RESET_DB:-FALSE}" = "TRUE" ]; then
  log "⚠️  RESET_DB=$RESET_DB — dropping database '$DB_NAME'"
  # Terminate any existing connections to the DB
  psql -h "$DB_HOST" -U "$DB_USER" -d postgres -c \
    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='${DB_NAME}' AND pid <> pg_backend_pid();" \
    > /dev/null 2>&1 || true
  psql -h "$DB_HOST" -U "$DB_USER" -d postgres -c "DROP DATABASE IF EXISTS \"${DB_NAME}\";"
  log "✓ Database '$DB_NAME' dropped — will be recreated below"
fi

# Check if database exists AND is initialized
if psql -h "$DB_HOST" -U "$DB_USER" -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname='${DB_NAME}'" | grep -q 1; then
  log "Database '$DB_NAME' exists"

  # Check if database is initialized by checking for ir_module_module table
  if psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -tAc "SELECT 1 FROM information_schema.tables WHERE table_name='ir_module_module'" | grep -q 1; then
    log "Database is initialized"
    # A database left with base Odoo but no tvbo module, as after an install that failed, gets the install; an upgrade would find nothing to upgrade.
    if ! psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -tAc "SELECT 1 FROM ir_module_module WHERE name='tvbo' AND state='installed'" | grep -q 1; then
      log "TVBO module is not installed - installing..."
      run_odoo -d "$DB_NAME" -i tvbo --stop-after-init --without-demo=True \
        --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
        --log-level=info
      log "✓ TVBO module installed"
    elif [ "${TVBO_UPGRADE:-0}" = "1" ]; then
      reconcile_schema pre   # bridge conflicting columns before Odoo's auto sync

      log "Upgrading TVBO module..."
      upgrade_rc=0
      run_odoo_soft -d "$DB_NAME" -u tvbo --stop-after-init --without-demo=True \
        --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
        --log-level=info || upgrade_rc=$?
      if [ "$upgrade_rc" -ne 0 ]; then
        # Known stale-Many2many-_rel abort: drop the offending table and retry
        # once. Anything else is a real failure — surface it normally.
        if drop_stale_m2m_from_log "$UPGRADE_LOG"; then
          log "Retrying TVBO upgrade after dropping stale relation table(s)..."
          run_odoo -d "$DB_NAME" -u tvbo --stop-after-init --without-demo=True \
            --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
            --log-level=info
          upgrade_rc=0   # run_odoo holds/exits on failure; reaching here = success
        else
          # Salvage + serve-in-degraded-mode, or hold loudly if unrecoverable.
          recover_or_serve_or_hold "$upgrade_rc"
        fi
      fi
      if [ "$upgrade_rc" -eq 0 ]; then
        log "✓ TVBO module upgraded"
      else
        log "⚠ TVBO module upgrade DEGRADED — continuing to serve (see banner above)"
      fi

      reconcile_schema post  # re-link stashed enum text now that FK columns exist
    else
      log "Skipping upgrade (set TVBO_UPGRADE=1 to force)"
    fi
  else
    log "Database exists but is not initialized - initializing..."
    run_odoo -d "$DB_NAME" -i base,website --stop-after-init --without-demo=True \
      --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
      --log-level=warn
    log "✓ Base modules installed"

    log "Installing TVBO module..."
    run_odoo -d "$DB_NAME" -i tvbo --stop-after-init --without-demo=True \
      --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
      --log-level=info
    log "✓ TVBO module installed"
  fi
else
  log "Creating database '$DB_NAME' and installing base modules..."
  run_odoo -d "$DB_NAME" -i base,website --stop-after-init --without-demo=True \
    --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
    --log-level=warn
  log "✓ Base modules installed"

  log "Installing TVBO module..."
  run_odoo -d "$DB_NAME" -i tvbo --stop-after-init --without-demo=True \
    --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
    --log-level=info
  log "✓ TVBO module installed"
fi

# TVBO_PUBLIC_URL becomes web.base.url (frozen, so an admin login from another address cannot replace it) and the default website's domain, which og:url uses; set before the docs import, which renders it into the docs links.
if [ -n "${TVBO_PUBLIC_URL:-}" ]; then
  if psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
    -c "INSERT INTO ir_config_parameter (key, value, create_uid, create_date, write_uid, write_date) VALUES ('web.base.url', '${TVBO_PUBLIC_URL}', 1, NOW(), 1, NOW()), ('web.base.url.freeze', 'True', 1, NOW(), 1, NOW()) ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, write_date = NOW(); UPDATE website SET domain = '${TVBO_PUBLIC_URL}' WHERE id = (SELECT res_id FROM ir_model_data WHERE module = 'website' AND name = 'default_website');" > /dev/null 2>&1; then
    log "✓ Public address set to ${TVBO_PUBLIC_URL}"
  else
    log "⚠ Could not set the public address (non-critical)"
  fi
fi

# ADMIN_PASSWORD, from the optional tvbo-odoo-admin secret, becomes the website admin's password on every start; unset, the password stays as it is.
set_admin_password() {
  local out
  [ -n "${ADMIN_PASSWORD:-}" ] || return 0
  log "Setting the admin user's password from ADMIN_PASSWORD..."
  set +e
  out=$(printf '%s\n' \
    'import os' \
    'env.ref("base.user_admin").password = os.environ["ADMIN_PASSWORD"]' \
    'env.cr.commit()' \
    'print("ADMIN_PASSWORD_SET")' \
    | odoo shell -d "$DB_NAME" --no-http \
        --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
        --log-level=warn 2>&1)
  set -e
  case "$out" in
    *ADMIN_PASSWORD_SET*) log "✓ admin password set" ;;
    *) log "⚠ could not set the admin password, the previous one stays; the last lines of the attempt:"; printf '%s\n' "$out" | tail -5 ;;
  esac
}

# Reconcile the KG's database side against ground truth on every deploy. Fresh
# install: post_init_hook already seeded, so this is a near no-op (all skipped).
# Upgrade-only deploy: the hook never ran, so this seeds. Either way it back-fills
# anything a prior ingestion lost — the version-independent alternative to RESET_DB.
reconcile_building_blocks
import_platform_docs
install_extra_modules
set_admin_password

# Mark website configurator as done to skip the wizard
log "Configuring website..."
if psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
  -c "INSERT INTO ir_config_parameter (key, value, create_uid, create_date, write_uid, write_date) VALUES ('website.configurator_done', 'True', 1, NOW(), 1, NOW()) ON CONFLICT (key) DO UPDATE SET value = 'True', write_date = NOW();" > /dev/null 2>&1; then
  psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -c "UPDATE website SET configurator_done = true;" > /dev/null 2>&1 || true
  log "✓ Website configured"
else
  log "⚠ Could not configure website (non-critical)"
fi

log "✓ TVBO initialization complete"
emit_kg_summary "startup" || true
if [ "${UPGRADE_DEGRADED:-0}" = "1" ]; then
  log "NOTE: starting in DEGRADED mode after a failed upgrade — fix the cause above and redeploy."
fi

# --- First-visit warmup (fire-and-forget) ------------------------------------
# Odoo compiles the website asset bundles, builds the per-worker routing map, and
# does the first `import tvbo` + KG DB reads LAZILY — on the first HTTP request.
# Without this, the first real visitor to the Knowledge Graph Browser (/tvbo/kg)
# or the docs pays that whole cold start ("takes ages to load"). We fork a warmup
# that waits for readiness, then hits exactly what a first-time KG visitor does,
# so the expensive work — the asset-bundle compile (persisted in ir.attachment,
# so it benefits every later request and worker) plus the tvbo import and
# schema/data caches — is already done. Backgrounded BEFORE `exec` so it runs
# alongside Odoo and can never touch the deploy/KG gate. Uses python3 (always
# present; curl/wget are not). Disable with TVBO_WARMUP=0.
warmup_first_visit() (
  set +e
  base="http://127.0.0.1:8069"
  # Wait up to ~120s for Odoo to accept requests (readiness = /web/health 200).
  ready=0
  for _ in $(seq 1 60); do
    if python3 - "$base" >/dev/null 2>&1 <<'PY'
import sys, urllib.request
urllib.request.urlopen(sys.argv[1] + "/web/health", timeout=3).read()
PY
    then ready=1; break; fi
    sleep 2
  done
  if [ "$ready" != "1" ]; then
    log "⚠ warmup: Odoo not ready after ~120s; skipping (non-critical)"
    return 0
  fi
  # Exactly what the KG Browser (kg_browser.js / kg_graph.js) and the docs page
  # fetch on first load — plus the specific video asset flagged as slow.
  python3 - "$base" <<'PY'
import sys, time, urllib.request
base = sys.argv[1]
paths = [
    "/tvbo/kg",                        # compiles the website frontend asset bundle
    "/tvbo/api/kg/schema",             # kg_browser.js fetch #1
    "/tvbo/api/kg/schema/classes",     # kg_browser.js fetch #2
    "/tvbo/api/kg/data",               # kg_browser.js fetch #3 (import tvbo + DB)
    "/tvbo/api/kg/graph?limit=200",    # kg_graph.js (graph view)
    "/docs/knowledge-graph",           # docs page asset bundle + first-visit HTML
    "/tvbo_platform_docs/static/img/poster-tvbo-find-and-inspect-a-model.webp",
    "/tvbo_platform_docs/static/video/tvbo-find-and-inspect-a-model.mp4",
]
for p in paths:
    t = time.time()
    try:
        r = urllib.request.urlopen(base + p, timeout=90); r.read()
        print(f"[warmup] {p} -> {r.status} in {time.time()-t:.1f}s", flush=True)
    except Exception as e:
        print(f"[warmup] {p} -> ERR {e}", flush=True)
PY
  log "✓ first-visit warmup complete (KG Browser + docs pre-compiled)"
)
if [ "${TVBO_WARMUP:-1}" = "1" ]; then
  warmup_first_visit &
fi

log "Starting Odoo server on port 8069..."
# Odoo's memory limits measure virtual size, which JAX alone takes to 2.5 GB, so they stay off by default and the pod's memory limit guards real memory.
exec odoo -d "$DB_NAME" \
  --db_host="$DB_HOST" --db_user="$DB_USER" --db_password="$DB_PASSWORD" \
  --db-filter="^${DB_NAME}$" \
  --log-level=${ODOO_LOG_LEVEL:-info} \
  --limit-memory-soft="${ODOO_LIMIT_MEMORY_SOFT:-0}" --limit-memory-hard="${ODOO_LIMIT_MEMORY_HARD:-0}" \
  "$@"
