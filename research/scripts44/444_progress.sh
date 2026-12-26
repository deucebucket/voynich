#!/usr/bin/env bash
# Round 44 progress: counts of finished jobs per phase.
R="$(cd "$(dirname "$0")/.." && pwd)/results44"
echo "ngram real $(wc -l < "$R/ngram_real.jsonl" 2>/dev/null) / 150, null $(wc -l < "$R/ngram_null.jsonl" 2>/dev/null) / 420"
echo "neural_pred $(wc -l < "$R/neural_pred.jsonl" 2>/dev/null)"
echo "pretrain $(wc -l < "$R/pretrain.jsonl" 2>/dev/null) / 80"
echo "transfer $(wc -l < "$R/transfer.jsonl" 2>/dev/null) / 1020"
