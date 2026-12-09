#!/bin/sh
set -eu

echo "NEXU_STATUS: boot"
if getent passwd nexus >/dev/null 2>&1; then
    echo "NEXU_CHECK: user-nexus-present"
else
    echo "NEXU_CHECK: user-nexus-missing"
fi
if [ -d /run/systemd/system ] && [ "$(cat /proc/1/comm)" = systemd ]; then
    echo "NEXU_CHECK: systemd-running"
else
    echo "NEXU_CHECK: systemd-not-running"
fi
printf 'Host: %s\n' "$(hostname)"
printf 'Kernel: %s\n' "$(uname -r)"

for service in docker postgresql nexus-server nexus-avatar open-jarvis open-eye; do
    if [ ! -d /run/systemd/system ]; then
        printf 'SERVICE %s: unknown (non-systemd init)\n' "$service"
    elif systemctl is-active --quiet "$service.service"; then
        printf 'SERVICE %s: active\n' "$service"
    else
        printf 'SERVICE %s: inactive\n' "$service"
    fi
done

if docker info >/dev/null 2>&1; then
    printf 'DOCKER: ready\n'
else
    printf 'DOCKER: unavailable\n'
fi
printf 'CGROUPS: '
if grep -Eq ' - cgroup2? ' /proc/self/mountinfo; then
    echo mounted
else
    echo unavailable
fi
