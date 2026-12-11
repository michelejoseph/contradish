# OpenTimestamps test proofs

These proofs are copied unchanged from the `examples/` folder of the OpenTimestamps client,
https://github.com/opentimestamps/opentimestamps-client (commit f3a9e92e4dcb89ed93396d71ec808b3290a438c4),
which is free software under the GNU Lesser General Public License, version 3 or later. They are test data
for `contradish/ots.py`; contradish does not include or link the client.

The expected values in `tests/test_log_anchor.py` were read with the reference library (python-opentimestamps
0.5.0). The merkle root and time of Bitcoin block 358391 were read from a public block explorer
(blockstream.info) on 2026-12-10.
