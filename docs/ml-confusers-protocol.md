# Common-confuser evaluation protocol

The Project 1 PDF requires testing unseen cries against common confusers such
as speech, music, household noise, and silence. This set is separate from the
20 cry + 20 non-cry ESC-50 test split in `ml-evaluation.md`.

## Inputs

| Group | Source | Clips | Notes |
|---|---|---:|---|
| Human vocal / speech-like | ESC-50: `laughing`, `coughing`, `sneezing`, `breathing`, `snoring` | 10 | CC BY-NC 3.0; audio kept outside Git |
| Household noise | ESC-50: `rain`, `sea_waves`, `vacuum_cleaner`, `washing_machine`, `keyboard_typing`, `clock_alarm`, `door_wood_knock` | 14 | CC BY-NC 3.0; audio kept outside Git |
| Speech | Windows SAPI text-to-speech | 2 | Synthetic voice; no real speaker recording |
| Music | Synthesized major/minor chord and arpeggio clips | 3 | Tonal confuser only; not a commercial music recording |
| Silence | Generated 16 kHz PCM16 | 3 | Digital silence |

Total: 32 clips. The ESC-50 clips are 5 s, 44.1 kHz mono; each is resampled to
16 kHz mono and reduced to the highest-RMS 2 s window, matching the production
window rule. Generated clips are already 16 kHz mono 2 s.

## Command

```sh
D:/tfvenv/Scripts/python.exe tools/evaluate_confusers.py
```

The script uses `backend/app/classifier.py` (YAMNet `baby cry, infant cry`) and
the two-adjacent-frame confirmation rule at thresholds 0.05 and 0.35. It writes
`docs/ml-confusers.json` and `docs/ml-confusers.md`.

## Limitations

- ESC-50 has no dedicated `speech` or `music` category. Speech is TTS, and the
  music clips are synthetic tonal signals. Neither substitutes for a broad
  speech/music corpus.
- The ESC-50 clips are source-dependent and small; this is a classroom check,
  not a production false-positive rate.
- Audio is not redistributed in the repository.
