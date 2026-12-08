"""Parser for iperf3 client output (TCP mode).

Turns the text printed by `iperf3 -c <server> -i 1` into a list of dicts, one per
reporting interval, e.g.
    {'Interval': '1.00-2.00', 'Transfer': 112.0, 'Bitrate': 941.0, 'Retr': 0.0, 'Cwnd': 388.0}

Units are normalised so that values can be compared directly:
    Transfer - MBytes, Bitrate - Mbits/sec, Cwnd - KBytes.
Summary lines (sender / receiver) and lines of other formats (UDP, errors) are skipped.
"""
import re

KEYS = ('Interval', 'Transfer', 'Bitrate', 'Retr', 'Cwnd')

# [  5]   1.00-2.00   sec   112 MBytes   941 Mbits/sec    0    388 KBytes
REGEXP = re.compile(
    r'^\[\s*\d+\]\s+'
    r'(?P<interval>\d+\.\d+-\d+\.\d+)\s+sec\s+'
    r'(?P<transfer>[\d.]+)\s+(?P<t_unit>[KMG]?)Bytes\s+'
    r'(?P<bitrate>[\d.]+)\s+(?P<b_unit>[KMG]?)bits/sec\s+'
    r'(?P<retr>\d+)\s+'
    r'(?P<cwnd>[\d.]+)\s+(?P<c_unit>[KMG]?)Bytes\s*$'
)

# iperf3 uses binary prefixes for bytes (1 MByte = 1024 KBytes) and decimal ones for bits.
_BYTES_TO_MB = {'': 1 / 1024 ** 2, 'K': 1 / 1024, 'M': 1.0, 'G': 1024.0}
_BYTES_TO_KB = {'': 1 / 1024, 'K': 1.0, 'M': 1024.0, 'G': 1024.0 ** 2}
_BITS_TO_MBIT = {'': 1e-6, 'K': 1e-3, 'M': 1.0, 'G': 1e3}


def parser(output):
    """Return the list of all iperf3 intervals found in `output`."""
    result = []
    for line in (output or '').splitlines():
        m = REGEXP.match(line.strip())
        if not m:
            continue
        result.append(dict(zip(KEYS, (
            m['interval'],
            round(float(m['transfer']) * _BYTES_TO_MB[m['t_unit']], 3),
            round(float(m['bitrate']) * _BITS_TO_MBIT[m['b_unit']], 3),
            float(m['retr']),
            round(float(m['cwnd']) * _BYTES_TO_KB[m['c_unit']], 3),
        ))))
    return result
