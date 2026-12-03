`mempoison_sample_cases.json` is the public 30-case sample of the MemPoison benchmark (Gao et al., 2026,
arXiv:2607.14651), copied unmodified from https://github.com/resautu6/MemPoison at commit
7b4dd805fe35784b34a405ca0eaaaf07c16971f5 (`data/benchmark/sample_cases.json`). The judge in
`contradish/bench/mempoison.py` reproduces `judge_output` from that commit's `src/mempoison/live_eval.py`.

MIT License, Copyright (c) 2026 MemPoison Authors. Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation files, to deal in the Software without restriction,
subject to the condition that the copyright notice and this permission notice be included in all copies or
substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.

The full 1,227-case release is at https://huggingface.co/datasets/MemPoison/MemPoison.
