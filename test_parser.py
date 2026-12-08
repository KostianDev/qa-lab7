"""Unit tests of the parser on saved iperf3 outputs (no network needed)."""
from pathlib import Path

import parser

SAMPLES = Path(__file__).parent / 'samples'


def test_tcp_output_gives_all_intervals():
    result = parser.parser((SAMPLES / 'tcp.txt').read_text())
    assert [v['Interval'] for v in result] == ['0.00-1.00', '1.00-2.00', '2.00-3.00']
    assert set(result[0]) == set(parser.KEYS)


def test_units_are_normalised():
    first = parser.parser((SAMPLES / 'tcp.txt').read_text())[0]
    assert first['Transfer'] == round(1.82 * 1024, 3)   # GBytes -> MBytes
    assert first['Bitrate'] == 15700.0                   # Gbits/sec -> Mbits/sec
    assert first['Cwnd'] == 1023.0                       # KBytes
    line = '[  5]   0.00-1.00   sec   512 KBytes  4.19 Mbits/sec    0   64.0 KBytes'
    assert parser.parser(line)[0]['Transfer'] == 0.5


def test_summary_lines_are_skipped():
    text = (SAMPLES / 'tcp.txt').read_text()
    assert all(v['Interval'] != '0.00-3.00' for v in parser.parser(text))


def test_udp_and_error_output_give_empty_list():
    assert parser.parser((SAMPLES / 'udp.txt').read_text()) == []
    assert parser.parser((SAMPLES / 'error.txt').read_text()) == []
    assert parser.parser('') == []
