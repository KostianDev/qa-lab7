"""Automated version of test case TC-IPERF-01 (see README)."""
import parser


class TestSuite:
    def test_iperf3_client_connection(self, client, thresholds):
        """iperf3 client connects to the server, and in every interval
        Transfer > min_transfer MBytes and Bitrate > min_bitrate Mbits/sec."""
        output, error = client
        min_transfer, min_bitrate = thresholds

        assert not error, f'iperf3 client returned an error: {error.strip()}'

        intervals = parser.parser(output)
        assert intervals, 'no iperf3 intervals found in the client output'

        for value in intervals:
            print(value)
        failed = [v for v in intervals
                  if not (v['Transfer'] > min_transfer and v['Bitrate'] > min_bitrate)]
        assert not failed, (
            f'{len(failed)} of {len(intervals)} intervals are below the limits '
            f'(Transfer > {min_transfer} MBytes, Bitrate > {min_bitrate} Mbits/sec), '
            f'first: {failed[0]}')
