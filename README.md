# iperf3 test automation with Python and pytest

Lab work "Basics of Python for test automation".
Author: Kostiantyn Verbytskyi, group IM-31.

| File | Purpose |
|---|---|
| `client.py` | Part 1: runs the iperf3 client with `subprocess.Popen`, returns `(stdout, stderr)`, prints intervals with Transfer > 2 MBytes and Bitrate > 20 Mbit/s |
| `parser.py` | Parses iperf3 TCP client output with `re` into `{'Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd'}` (MBytes, Mbit/s, KBytes) |
| `conftest.py` | Part 2 fixtures: `server` (SSH via paramiko, starts a one-shot `iperf3 -s -1`, stops it and closes SSH in teardown), `client` (runs the client) |
| `iperf_test.py` | Automated test TC-IPERF-01 |
| `test_parser.py`, `samples/` | Unit tests of the parser on saved outputs (no network) |

## Setup

Server machine: `iperf3`, running SSH server, TCP port 5201 open.
Client machine:
```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Part 1
```sh
# on the server
iperf3 -s
# on the client
python3 client.py <server_ip> [-t 10] [--min-transfer 2] [--min-bitrate 20]
```

## Part 2
```sh
export IPERF_SERVER=<server_ip> IPERF_USER=<ssh_user>   # IPERF_PASSWORD if no SSH key
pytest -v                                   # all tests
pytest -v iperf_test.py --min-bitrate 3000  # negative case: limit above the link speed
```
Options: `--server-ip`, `--ssh-user`, `--ssh-password`, `--ssh-port`, `--duration`, `--min-transfer`, `--min-bitrate`.
