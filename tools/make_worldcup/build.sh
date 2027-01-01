#!/bin/bash
# 모델을 모두 다시 만든다(순서는 상관없다)
cd "$(dirname "$0")" && mkdir -p build && for f in stadium land north park trees signs; do python3 $f.py || exit 1; done
