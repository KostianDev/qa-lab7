"""Fixtures for the iperf3 tests.

The server fixture connects to the remote machine over SSH (paramiko) and starts a
one-shot iperf3 server there; the client fixture runs the iperf3 client locally.

Connection settings come from command-line options or environment variables:
    --server-ip   / IPERF_SERVER    address of the server machine
    --ssh-user    / IPERF_USER      SSH user on the server
    --ssh-password/ IPERF_PASSWORD  SSH password (empty = use SSH keys)
    --ssh-port    / IPERF_SSH_PORT  default 22
    --duration    / IPERF_TIME      iperf3 test duration, s (default 10)
    --min-transfer, --min-bitrate   thresholds checked by the test (default 2 MBytes, 20 Mbit/s)
"""
import os
import time

import paramiko
import pytest

from client import client as run_client

IPERF_PORT = 5201


def pytest_addoption(parser):
    env = os.environ.get
    parser.addoption('--server-ip', default=env('IPERF_SERVER', ''))
    parser.addoption('--ssh-user', default=env('IPERF_USER', ''))
    parser.addoption('--ssh-password', default=env('IPERF_PASSWORD', ''))
    parser.addoption('--ssh-port', type=int, default=int(env('IPERF_SSH_PORT', '22')))
    parser.addoption('--duration', type=int, default=int(env('IPERF_TIME', '10')))
    parser.addoption('--min-transfer', type=float, default=2.0)
    parser.addoption('--min-bitrate', type=float, default=20.0)


@pytest.fixture(scope='session')
def settings(request):
    opt = request.config.getoption
    if not opt('--server-ip') or not opt('--ssh-user'):
        pytest.exit('Set --server-ip and --ssh-user (or IPERF_SERVER / IPERF_USER)', returncode=4)
    return {name: opt('--' + name) for name in
            ('server-ip', 'ssh-user', 'ssh-password', 'ssh-port', 'duration',
             'min-transfer', 'min-bitrate')}


@pytest.fixture(scope='function')
def server(settings):
    """Start an iperf3 server on the remote machine over SSH.

    Yields an error message ('' if the server is running). Teardown stops the
    server and closes the SSH connection.
    """
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(settings['server-ip'], port=settings['ssh-port'],
                    username=settings['ssh-user'],
                    password=settings['ssh-password'] or None,
                    timeout=10)
    except Exception as e:  # authentication, refused connection, timeout, ...
        yield f'SSH connection to {settings["server-ip"]} failed: {e}'
        return

    pid = ''
    try:
        # -1: serve one client and exit; output goes to a log file to read errors from
        _, out, _ = ssh.exec_command(
            f'nohup iperf3 -s -1 -p {IPERF_PORT} > /tmp/iperf3_pytest.log 2>&1 & echo $!')
        pid = out.read().decode().strip()
        time.sleep(1)
        # alive = process exists and is not a zombie
        _, out, _ = ssh.exec_command(
            f"grep -qs '^State:.*[RS]' /proc/{pid}/status && echo alive")
        if out.read().decode().strip() == 'alive':
            error = ''
        else:
            _, out, _ = ssh.exec_command('cat /tmp/iperf3_pytest.log')
            error = 'iperf3 server did not start: ' + out.read().decode().strip()
        yield error
    finally:
        if pid:
            ssh.exec_command(f'kill {pid} 2>/dev/null')
        ssh.close()


@pytest.fixture(scope='function')
def client(server, settings):
    """Run the iperf3 client against the server and return (stdout, stderr)."""
    if server:
        return '', server
    return run_client(settings['server-ip'], settings['duration'], IPERF_PORT)


@pytest.fixture(scope='session')
def thresholds(settings):
    return settings['min-transfer'], settings['min-bitrate']
