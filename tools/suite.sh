#!/bin/bash
# the balance suite: tools/suite.sh plan | run short | run long | report | list      (what each does: head of tools/suite.py). The proof that Baby, Mama and Papa play as they should: tools/suite.sh proof
cd "$(dirname "$0")/.."; [ "$1" = proof ] && { shift; exec python -X utf8 tools/suite_proof.py "$@"; }
exec python -X utf8 tools/suite.py "$@"
