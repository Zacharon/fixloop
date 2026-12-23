#!/bin/sh
# web start|stop : a small web service owned by the "app" user.
# Settings: /etc/web.conf (BIND, PORT). Content: /srv/web. Log: /data/web.log. PID: /run/web.pid
case "$1" in
stop) [ -f /run/web.pid ] && kill "$(cat /run/web.pid)" 2>/dev/null; rm -f /run/web.pid; sleep 0.3 ;;
start)
  old=$(cat /run/web.pid 2>/dev/null)
  [ -n "$old" ] && kill -0 "$old" 2>/dev/null && { echo "web: already running"; exit 0; }
  touch /run/web.pid && chown app /run/web.pid
  su app -s /bin/sh -c '
    . /etc/web.conf || exit 1
    echo "starting" > /data/web.log || { echo "cannot write log" >&2; exit 1; }
    cat /srv/web/index.html > /dev/null || exit 1
    nohup python -m http.server "$PORT" --bind "$BIND" --directory /srv/web >> /data/web.log 2>&1 &
    echo $! > /run/web.pid'
  pid=$(cat /run/web.pid)
  n=0
  while kill -0 "$pid" 2>/dev/null && [ $n -lt 100 ]; do
    ss -ltnp | grep -q "pid=$pid," && { echo "web: running"; exit 0; }
    n=$((n + 1)); sleep 0.2
  done
  echo "web: FAILED to start"; cat /data/web.log; exit 1 ;;
*) echo "usage: web start|stop"; exit 2 ;;
esac
