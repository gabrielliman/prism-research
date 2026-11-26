#!/mnt/scratch/scheduler/polyax-env/bin/python3
"""Polyaxon CLI that keeps every call on the main host (POLYAXON_HOST, https://sc.kunumi.io).

By default the client sends artifact uploads and downloads (the streams API) to the run's agent host
(`settings.agent.url`, https://ax.sc.kunumi.io). When that host is down (2026-11-23/24: TCP 443 refused for ~22 h,
uploads ended in StaleUpload and downloads timed out) the main host still serves the same streams API, so this
wrapper turns the switch off. Use it exactly like the `polyaxon` binary, e.g.
  POLYAXON=polyaxon/plx_main_host.py polyaxon/submit.sh          (submit.sh honours POLYAXON)
  F4_PLX=polyaxon/plx_main_host.py polyaxon/f4_driver_start.sh f15 <stage>
"""
import sys

from polyaxon._client.run import RunClient

RunClient._use_agent_host = lambda self: None  # stay on POLYAXON_HOST

from polyaxon.cli import cli  # noqa: E402

if __name__ == "__main__":
    sys.argv[0] = sys.argv[0].removesuffix(".py")
    sys.exit(cli())
