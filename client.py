"""Part 1: run an iperf3 client from Python with subprocess and filter the result.

Usage:
    python3 client.py <server_ip> [-t 10] [--min-transfer 2] [--min-bitrate 20]
The iperf3 server is started by hand on the other machine:  iperf3 -s
"""
import argparse
import subprocess
import sys

import parser

server_ip = ''


def client(server_ip, duration=10, port=5201):
    """Connect to an iperf3 server and return (stdout, stderr) of the client.

    stderr is an empty string when the run succeeded.
    """
    cmd = ['iperf3', '-c', server_ip, '-p', str(port), '-t', str(duration), '-i', '1']
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except FileNotFoundError:
        return '', 'iperf3 is not installed on the client'
    try:
        out, err = proc.communicate(timeout=duration + 15)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, err = proc.communicate()
        err = (err or '') + f'iperf3 client did not finish in {duration + 15} s'
    if proc.returncode != 0 and not err:
        err = f'iperf3 exited with code {proc.returncode}'
    return out, err


def main():
    ap = argparse.ArgumentParser(description='iperf3 client with result filtering')
    ap.add_argument('server_ip', nargs='?', default=server_ip)
    ap.add_argument('-t', '--time', type=int, default=10, help='test duration, s')
    ap.add_argument('-p', '--port', type=int, default=5201)
    ap.add_argument('--min-transfer', type=float, default=2, help='MBytes per interval')
    ap.add_argument('--min-bitrate', type=float, default=20, help='Mbits/sec')
    args = ap.parse_args()
    if not args.server_ip:
        ap.error('server_ip is required')

    result, error = client(args.server_ip, args.time, args.port)
    if error:
        print(f'ERROR: {error.strip()}')
        sys.exit(1)

    intervals = parser.parser(result)
    print(f'Parsed {len(intervals)} intervals')
    for value in intervals:
        if value['Transfer'] > args.min_transfer and value['Bitrate'] > args.min_bitrate:
            print(value)


if __name__ == '__main__':
    main()
