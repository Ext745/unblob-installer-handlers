#!/usr/bin/env bash
# Ephemeral self-hosted runner in a restart loop: register, take one job,
# deregister, repeat. Needs GH_RUNNER_PAT (fine-grained, this repo only,
# Administration: read/write) and GH_REPO (owner/name) from .env.
#
# On `docker stop` (SIGTERM) the runner signs off: run.sh stops the listener,
# which ends its session on GitHub (a job still running is cancelled), and
# config.sh removes the registration. Without that, a recreated container met
# "A session for this runner already exists", and a job queued meanwhile stayed
# queued for 30 minutes (2026-12-12). A registration left by a container that
# died without stopping (SIGKILL, power loss) is deleted at the next start.
# compose.yaml's stop_grace_period gives the sign-off time to finish.
set -u
cd /home/ubuntu/actions-runner
: "${GH_RUNNER_PAT:?set GH_RUNNER_PAT in .devcontainer/.env}"
: "${GH_REPO:?set GH_REPO in .devcontainer/.env}"
name="unblob-installer-handlers-$(hostname)"

api() {  # api METHOD PATH: the repository's runners API, with the PAT
    curl -fsS -X "$1" -H "Authorization: Bearer $GH_RUNNER_PAT" \
         -H "Accept: application/vnd.github+json" \
         "https://api.github.com/repos/$GH_REPO/actions/runners$2"
}

# Sleep in the background: bash runs a trap only between commands, and wait
# returns at once on a signal where a foreground sleep would not.
pause() { sleep "$1" & wait $!; }

child=0
stop() {
    echo "runner-loop: stopping; signing the runner off" >&2
    if [ "$child" -gt 0 ]; then
        kill -TERM "$child" 2>/dev/null   # run.sh sends SIGINT to the listener
        wait "$child"
    fi
    if [ -f .runner ]; then
        t=$(api POST /remove-token | jq -r .token)
        if [ -n "$t" ] && [ "$t" != null ] && ./config.sh remove --token "$t"; then
            echo "runner-loop: registration removed" >&2
        else
            echo "runner-loop: registration not removed (already gone after its job?); the next start deletes it" >&2
        fi
    fi
    exit 0
}
trap stop TERM INT
export RUNNER_MANUALLY_TRAP_SIG=1   # run.sh then traps TERM/INT and stops the listener cleanly

while true; do
    # Only this container uses this name (host network: the host's name), so
    # any registration under it now is left over from an earlier container.
    for id in $(api GET "?name=$name" | jq -r '.runners[]?.id'); do
        api DELETE "/$id" && echo "runner-loop: deleted leftover registration $id" >&2
    done
    token=$(  # scrub:allow command substitution, no value here
        api POST /registration-token | jq -r .token)
    if [ -z "$token" ] || [ "$token" = null ]; then
        echo "runner-loop: no registration token (PAT expired or lacks Administration?); retrying in 60 s" >&2
        pause 60; continue
    fi
    # An ephemeral runner is deleted on the server after its job, but its
    # local registration stays; config.sh then refuses to register again.
    rm -f .runner .credentials .credentials_rsaparams
    ./config.sh --unattended --ephemeral --replace \
        --url "https://github.com/$GH_REPO" --token "$token" \
        --name "$name" --labels testbench --work _work
    ./run.sh &
    child=$!
    wait "$child"
    child=0
    pause 5
done
