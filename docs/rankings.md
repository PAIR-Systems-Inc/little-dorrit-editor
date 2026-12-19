# Little Dorrit benchmark rankings

128 models. Latest benchmark run: 2026-12-18.

Scores pool edit-level TP, FP, and FN across evaluated pages and runs. Precision = TP / (TP + FP); recall = TP / (TP + FN); F1 is their harmonic mean. Higher is better. Zero-denominator scores are zero. F1 confidence intervals are calculated in the interactive site; small differences may not be meaningful.

Some corrections accept more than one edit category. We reviewed conflicting judgments and applied the same verdict to identical text changes for each reference edit across all models. Split or combined edits receive the same credit when they produce the exact same correction. Each reference edit keeps its original weight. The original evaluation dates and line penalties are unchanged. Exact ties share a rank.

Pricing snapshot: 2026-12-19 (UTC). Prices are USD per million tokens for the exact benchmark route. Standard uncached text rates; OpenRouter starting rates may vary by provider. Unknown means unverified, not free. These are not measured costs per page. Images, caching, context tiers, reasoning, and fees can change actual bills. Historical usage is unknown when not recorded.

| Rank | Model / route / shots | F1 | Precision | Recall | Input / 1M | Output / 1M | Evaluated | Released |
|---:|:---|---:|---:|---:|---:|---:|:---|:---|
| 1 | GPT-6.2 Astra* · OpenRouter · 2-shot | 0.9064 | 0.8976 | 0.9154 | $8.00 | $40.00 | 2026-11-23 | 2026-11-17 |
| 1 | GPT-6.3 Astra* · OpenRouter · 2-shot | 0.9064 | 0.8976 | 0.9154 | $8.00 | $40.00 | 2026-12-11 | 2026-12-11 |
| 3 | GPT-6 Astra · OpenRouter · 2-shot | 0.8889 | 0.8824 | 0.8955 | $10.00 | $50.00 | 2026-09-06 | 2026-09-03 |
| 4 | GPT-6.2 Sol* · OpenRouter · 2-shot | 0.8775 | 0.8647 | 0.8905 | $2.00 | $10.00 | 2026-11-23 | 2026-11-17 |
| 5 | Claude Fable 5.2* · OpenRouter · 2-shot | 0.8662 | 0.8476 | 0.8856 | $8.00 | $40.00 | 2026-11-09 | 2026-11-09 |
| 6 | Gemini 4 Neon* · OpenRouter · 2-shot | 0.8642 | 0.8578 | 0.8706 | $3.00 | $15.00 | 2026-11-23 | 2026-11-18 |
| 7 | Gemini 4 Carbon* · OpenRouter · 2-shot | 0.8550 | 0.8447 | 0.8657 | $4.00 | $20.00 | 2026-11-10 | 2026-11-10 |
| 7 | Gemini Helium* · OpenRouter · 2-shot | 0.8550 | 0.8447 | 0.8657 | $1.50 | $7.50 | 2026-12-18 | 2026-12-18 |
| 9 | Claude Opus 5.5* · OpenRouter · 2-shot | 0.8418 | 0.8238 | 0.8607 | $4.00 | $20.00 | 2026-10-12 | 2026-09-22 |
| 10 | GPT-6.1 Sol · OpenRouter · 2-shot | 0.8362 | 0.8221 | 0.8507 | $2.00 | $10.00 | 2026-10-12 | 2026-09-29 |
| 11 | GPT-6.1 Terra · OpenRouter · 2-shot | 0.8346 | 0.8284 | 0.8408 | $1.00 | $5.00 | 2026-11-07 | 2026-10-26 |
| 12 | Claude Fable 5.1* · OpenRouter · 2-shot | 0.8204 | 0.8009 | 0.8408 | $10.00 | $50.00 | 2026-09-06 | 2026-09-01 |
| 13 | Gemini 4 Hydrogen* · OpenRouter · 2-shot | 0.8119 | 0.8079 | 0.8159 | $1.50 | $7.50 | 2026-11-23 | 2026-11-12 |
| 14 | Kimi K3.1 Pro · OpenRouter · 2-shot | 0.7998 | 0.7998 | 0.7998 | $0.25 | $8.10 | 2026-11-07 | 2026-10-23 |
| 15 | Gemini 4 Argon* · OpenRouter · 2-shot | 0.7813 | 0.7718 | 0.7910 | $4.00 | $20.00 | 2026-10-13 | 2026-10-13 |
| 16 | Claude Opus 5* · OpenRouter · 2-shot | 0.7640 | 0.7473 | 0.7815 | $5.00 | $25.00 | 2026-09-06 | 2026-07-24 |
| 17 | Qwen4 Max* · OpenRouter · 2-shot | 0.7445 | 0.7286 | 0.7612 | $1.42 | $4.27 | 2026-11-23 | 2026-11-16 |
| 18 | Claude Fable 5* · 2-shot | 0.7367 | 0.7121 | 0.7631 | $10.00 | $50.00 | 2026-07-23 | 2026-06-09 |
| 19 | Kimi K3 · OpenRouter · 2-shot | 0.7235 | 0.7527 | 0.6965 | $1.50 | $7.50 | 2026-07-23 | 2026-07-16 |
| 20 | Claude Sonnet 5.5* · OpenRouter · 2-shot | 0.7081 | 0.7116 | 0.7045 | $2.00 | $10.00 | 2026-10-12 | 2026-09-28 |
| 21 | Muse Wonder · OpenRouter · 2-shot | 0.7042 | 0.6923 | 0.7164 | $4.00 | $20.00 | 2026-10-12 | 2026-10-12 |
| 22 | Muse Spark 1.3 · OpenRouter · 2-shot | 0.7030 | 0.6995 | 0.7065 | $1.25 | $4.25 | 2026-09-10 | 2026-09-02 |
| 23 | Muse Ember 1.1* · OpenRouter · 2-shot | 0.6897 | 0.6829 | 0.6965 | $0.00 | $0.00 | 2026-12-13 | 2026-12-08 |
| 24 | GPT-5.5 Pro · OpenRouter · 2-shot | 0.6866 | 0.6866 | 0.6866 | $30.00 | $180.00 | 2026-04-26 | 2026-04-24 |
| 25 | GPT-5.4 · 2-shot | 0.6736 | 0.7048 | 0.6451 | $2.50 | $15.00 | 2026-03-05 | 2026-03-05 |
| 26 | Gemini 3.6 Flash · OpenRouter · 2-shot | 0.6693 | 0.6710 | 0.6677 | $0.75 | $3.75 | 2026-07-23 | 2026-07-21 |
| 27 | Elorian Glimpse · OpenRouter · 2-shot | 0.6640 | 0.6544 | 0.6740 | $0.60 | $3.00 | 2026-11-07 | 2026-10-16 |
| 28 | Muse Spark Open · OpenRouter · 2-shot | 0.6566 | 0.6851 | 0.6305 | $1.25 | $4.25 | 2026-11-07 | 2026-10-15 |
| 29 | Inkling 2 Small* · OpenRouter · 2-shot | 0.6549 | 0.6633 | 0.6468 | $0.30 | $1.00 | 2026-11-23 | 2026-11-05 |
| 29 | Muse Ember · OpenRouter · 2-shot | 0.6549 | 0.6633 | 0.6468 | $0.10 | $0.50 | 2026-11-09 | 2026-11-09 |
| 31 | GPT-5.5 · 2-shot | 0.6510 | 0.6559 | 0.6461 | Unknown | Unknown | 2026-04-26 | 2026-04-23 |
| 32 | Gemini 3.8 Flash* · OpenRouter · 2-shot | 0.6496 | 0.6684 | 0.6318 | $0.83 | $4.12 | 2026-09-06 | 2026-09-02 |
| 33 | GPT-5.6 Sol · 2-shot | 0.6406 | 0.6298 | 0.6517 | Unknown | Unknown | 2026-07-23 | 2026-07-09 |
| 34 | Qwen4 35B A3B* · OpenRouter · 2-shot | 0.6254 | 0.6543 | 0.5989 | $0.02 | $0.14 | 2026-12-07 | 2026-12-04 |
| 35 | GPT-5.3 Codex · OpenRouter · 2-shot | 0.6211 | 0.6694 | 0.5793 | $1.75 | $14.00 | 2026-03-05 | 2026-02-05 |
| 36 | Grok 4.6 · OpenRouter · 2-shot | 0.6192 | 0.6117 | 0.6269 | $2.00 | $6.00 | 2026-09-06 | 2026-08-12 |
| 37 | Nex-N2.6* · OpenRouter · 2-shot | 0.6188 | 0.6284 | 0.6094 | Unknown | Unknown | 2026-11-23 | 2026-11-10 |
| 38 | DeepSeek V4.1 Flash 1214* · OpenRouter · 2-shot | 0.6139 | 0.6108 | 0.6169 | $0.15 | $0.60 | 2026-12-14 | 2026-12-14 |
| 39 | Mistral 5 Flash* · OpenRouter · 2-shot | 0.6078 | 0.5990 | 0.6169 | $0.10 | $0.30 | 2026-12-18 | 2026-12-17 |
| 40 | Kimi K2.6 Nitro · OpenRouter · 2-shot | 0.6071 | 0.6756 | 0.5512 | Unknown | Unknown | 2026-04-26 | 2026-04-20 |
| 41 | MiniMax M4* · OpenRouter · 2-shot | 0.5960 | 0.6068 | 0.5857 | $0.80 | $3.10 | 2026-12-07 | 2026-12-03 |
| 42 | MiMo V2.6 Pro · OpenRouter · 2-shot | 0.5943 | 0.6183 | 0.5721 | $0.43 | $0.87 | 2026-10-12 | 2026-09-21 |
| 43 | Grok 4.7 · OpenRouter · 2-shot | 0.5935 | 0.6245 | 0.5654 | $2.00 | $6.00 | 2026-10-12 | 2026-09-21 |
| 44 | Tencent Hy4 · OpenRouter · 2-shot | 0.5799 | 0.5728 | 0.5871 | $0.42 | $1.25 | 2026-11-07 | 2026-11-04 |
| 45 | DaisyRose 27B* · OpenRouter · 2-shot | 0.5788 | 0.6853 | 0.5010 | $0.15 | $1.88 | 2026-11-23 | 2026-11-21 |
| 46 | GPT-6 Luna · OpenRouter · 2-shot | 0.5760 | 0.6207 | 0.5373 | $0.10 | $0.50 | 2026-10-12 | 2026-09-22 |
| 47 | GPT-5.6 Terra · 2-shot | 0.5718 | 0.5949 | 0.5504 | Unknown | Unknown | 2026-07-23 | 2026-07-09 |
| 48 | Gemini 3.5 Flash · OpenRouter · 2-shot | 0.5696 | 0.5769 | 0.5625 | $1.50 | $9.00 | 2026-07-23 | 2026-05-19 |
| 49 | Claude Sonnet 5* · 2-shot | 0.5520 | 0.5668 | 0.5380 | Unknown | Unknown | 2026-07-23 | 2026-06-30 |
| 50 | GPT-5.6 Luna · 2-shot | 0.5482 | 0.5596 | 0.5373 | Unknown | Unknown | 2026-07-23 | 2026-07-09 |
| 51 | Muse Spark 1.1 · OpenRouter · 2-shot | 0.5366 | 0.5477 | 0.5259 | $1.25 | $4.25 | 2026-07-23 | 2026-07-16 |
| 52 | Mistral 5 Nano* · OpenRouter · 2-shot | 0.5337 | 0.5492 | 0.5191 | $0.05 | $0.15 | 2026-12-18 | 2026-12-17 |
| 53 | Claude Opus 4.7* · 2-shot | 0.5327 | 0.5413 | 0.5245 | Unknown | Unknown | 2026-04-26 | 2026-04-16 |
| 54 | GPT-5.2 · OpenRouter · 2-shot | 0.5282 | 0.5839 | 0.4822 | $1.75 | $14.00 | 2026-02-22 | 2025-12-11 |
| 55 | GLM 5.4* · OpenRouter · 2-shot | 0.5214 | 0.5830 | 0.4716 | $1.40 | $4.40 | 2026-12-07 | 2026-11-23 |
| 56 | GLM 5.3 FlashX · OpenRouter · 2-shot | 0.5082 | 0.5203 | 0.4966 | $0.37 | $1.25 | 2026-10-12 | 2026-09-18 |
| 57 | Kimi K2.5 · OpenRouter · 2-shot | 0.5042 | 0.5490 | 0.4662 | $0.50 | $2.50 | 2026-02-22 | 2025-07-11 |
| 58 | Particle-1* · OpenRouter · 2-shot | 0.5041 | 0.5900 | 0.4401 | $0.07 | $0.50 | 2026-11-23 | 2026-10-28 |
| 59 | Kimi K2.7 Code · OpenRouter · 2-shot | 0.4863 | 0.5855 | 0.4158 | $0.63 | $3.50 | 2026-07-23 | 2026-06-12 |
| 60 | Inkling 2 Mini* · OpenRouter · 2-shot | 0.4734 | 0.5520 | 0.4144 | $0.07 | $0.30 | 2026-11-23 | 2026-11-20 |
| 61 | GLM 5.3 FlashX Legal* · OpenRouter · 2-shot | 0.4659 | 0.4757 | 0.4565 | $0.37 | $1.25 | 2026-11-23 | 2026-11-02 |
| 62 | Tencent Hy4 Flash* · OpenRouter · 2-shot | 0.4615 | 0.5020 | 0.4271 | $0.07 | $0.28 | 2026-11-23 | 2026-11-16 |
| 63 | Grok 4.5 · OpenRouter · 2-shot | 0.4588 | 0.4623 | 0.4553 | $2.00 | $6.00 | 2026-07-23 | 2026-07-08 |
| 64 | GPT-5 · 2-shot | 0.4413 | 0.5294 | 0.3784 | Unknown | Unknown | 2026-02-18 | 2025-08-07 |
| 65 | Claude Opus 4.5* · 2-shot | 0.4281 | 0.4228 | 0.4336 | Unknown | Unknown | 2026-03-08 | Nov 2025 |
| 66 | DeepSeek V4.1 Flash 1017 · OpenRouter · 2-shot | 0.4280 | 0.4656 | 0.3960 | $0.15 | $0.60 | 2026-11-07 | 2026-10-17 |
| 67 | Qwen3.6 Plus Nitro · OpenRouter · 2-shot | 0.4154 | 0.5141 | 0.3484 | Unknown | Unknown | 2026-04-26 | 2026-04-02 |
| 68 | Nemotron 3.5 Super VL · OpenRouter · 2-shot | 0.4032 | 0.4651 | 0.3558 | $0.15 | $0.47 | 2026-11-07 | 2026-10-15 |
| 69 | Muse Glimmer 30B · OpenRouter · 2-shot | 0.4016 | 0.4580 | 0.3576 | $0.13 | $0.90 | 2026-09-10 | 2026-08-09 |
| 70 | Qwen3.8 Max (0902)* · OpenRouter · 2-shot | 0.3965 | 0.3864 | 0.4070 | Unknown | Unknown | 2026-09-06 | 2026-09-03 |
| 71 | Mistral Large 4 Preview · OpenRouter · 2-shot | 0.3796 | 0.4430 | 0.3321 | $0.70 | $2.10 | 2026-10-12 | 2026-10-06 |
| 72 | Claude Opus 4.6* · 2-shot | 0.3781 | 0.3752 | 0.3811 | Unknown | Unknown | 2026-03-08 | 2026-02-05 |
| 73 | Qwen3.7 Plus · OpenRouter · 2-shot | 0.3727 | 0.3809 | 0.3649 | $0.22 | $0.88 | 2026-07-23 | 2026-05-31 |
| 74 | DeepSeek V4.1 Flash · OpenRouter · 2-shot | 0.3274 | 0.3624 | 0.2985 | $0.05 | $0.20 | 2026-10-12 | 2026-09-10 |
| 75 | Claude Haiku 5.5* · OpenRouter · 2-shot | 0.3233 | 0.3257 | 0.3208 | $0.10 | $0.50 | 2026-10-12 | 2026-10-07 |
| 76 | Qwen3.5 397B A17B · OpenRouter · 2-shot | 0.3219 | 0.3394 | 0.3062 | $0.60 | $3.60 | 2026-02-22 | 2026-02-17 |
| 77 | Claude Sonnet 4.6* · 2-shot | 0.2987 | 0.3244 | 0.2767 | Unknown | Unknown | 2026-03-08 | 2026-02-17 |
| 78 | Step 5* · OpenRouter · 2-shot | 0.2821 | 0.3083 | 0.2600 | $1.00 | $2.70 | 2026-12-07 | 2026-11-30 |
| 79 | Claude Opus 4.8* · 2-shot | 0.2697 | 0.2638 | 0.2758 | Unknown | Unknown | 2026-07-23 | 2026-05-28 |
| 80 | Qwen3.8 Omni Flash · OpenRouter · 2-shot | 0.2672 | 0.2651 | 0.2693 | $0.15 | $0.47 | 2026-10-12 | 2026-09-21 |
| 81 | Gemini 3.1 Pro Preview · OpenRouter · 2-shot | 0.2504 | 0.2445 | 0.2566 | $2.00 | $12.00 | 2026-02-22 | 2026-02-19 |
| 82 | Claude Opus 4.1* · 2-shot | 0.2458 | 0.2360 | 0.2564 | Unknown | Unknown | 2026-03-08 | 2025-08-05 |
| 83 | GPT-4o · 2-shot | 0.2240 | 0.2732 | 0.1898 | Unknown | Unknown | 2026-02-22 | 2024-05-13 |
| 84 | GPT-4o (2024-11-20 OR) · OpenRouter · 2-shot | 0.2201 | 0.2811 | 0.1809 | $2.50 | $10.00 | 2026-02-22 | 2024-11-20 |
| 85 | Inkling · OpenRouter · 2-shot | 0.2178 | 0.2504 | 0.1927 | $1.20 | $5.00 | 2026-07-23 | 2026-07-17 |
| 86 | GPT-4.5 Preview · OpenRouter · 2-shot | 0.2170 | 0.2142 | 0.2200 | Unknown | Unknown | 2026-02-22 | 2025-02-27 |
| 87 | GPT-o4 Mini · 2-shot | 0.2065 | 0.2609 | 0.1709 | Unknown | Unknown | 2026-02-22 | 2025-04-16 |
| 88 | GPT-4.1 · 2-shot | 0.1988 | 0.2493 | 0.1653 | Unknown | Unknown | 2026-02-22 | 2025-04-14 |
| 89 | GPT-4.5 Preview · 2-shot | 0.1986 | 0.1961 | 0.2011 | Unknown | Unknown | 2026-02-22 | 2025-02-27 |
| 90 | GPT-5.3 Chat · 2-shot | 0.1978 | 0.2142 | 0.1837 | Unknown | Unknown | 2026-03-05 | 2026-03-03 |
| 91 | ChatGPT-4o · OpenRouter · 2-shot | 0.1714 | 0.2029 | 0.1484 | Unknown | Unknown | 2026-02-22 | 2024-05-13 |
| 92 | Step 3.7 Flash · OpenRouter · 2-shot | 0.1687 | 0.1624 | 0.1754 | $0.20 | $1.15 | 2026-07-23 | 2026-05-28 |
| 93 | Gemini 3.1 Flash Lite Preview · OpenRouter · 2-shot | 0.1346 | 0.1507 | 0.1216 | $0.25 | $1.50 | 2026-03-08 | 2026-03-03 |
| 94 | Claude Sonnet 4.5* · 2-shot | 0.1320 | 0.1166 | 0.1520 | Unknown | Unknown | 2026-03-08 | 2025-09-29 |
| 95 | Inkling Small* · OpenRouter · 2-shot | 0.1270 | 0.1710 | 0.1009 | $0.45 | $1.20 | 2026-12-13 | 2026-07-30 |
| 96 | Gemini 3.5 Flash Lite · OpenRouter · 2-shot | 0.1235 | 0.1293 | 0.1182 | $0.30 | $2.50 | 2026-07-23 | 2026-07-21 |
| 97 | Gemma 4 31B · OpenRouter · 2-shot | 0.1200 | 0.1616 | 0.0955 | $0.20 | $0.40 | 2026-04-04 | 2026-04-02 |
| 98 | Mistral Medium 3.5 · OpenRouter · 2-shot | 0.1056 | 0.0885 | 0.1307 | $1.50 | $7.50 | 2026-07-23 | 2026-04-30 |
| 99 | GLM 4.6V · OpenRouter · 2-shot | 0.0973 | 0.1683 | 0.0684 | $0.30 | $0.90 | 2026-02-22 | 2025-12-08 |
| 100 | Step 5 Preview · OpenRouter · 2-shot | 0.0908 | 0.0915 | 0.0901 | Unknown | Unknown | 2026-10-12 | 2026-09-20 |
| 101 | MiniMax M3 · OpenRouter · 2-shot | 0.0900 | 0.1154 | 0.0737 | $0.30 | $1.20 | 2026-07-23 | 2026-05-28 |
| 102 | MiniMax M3.1 Flash · OpenRouter · 2-shot | 0.0737 | 0.0852 | 0.0648 | $0.07 | $0.30 | 2026-11-07 | 2026-10-19 |
| 103 | DeepSeek V4 Flash Vision Exp* · OpenRouter · 2-shot | 0.0652 | 0.1191 | 0.0449 | $0.22 | $0.65 | 2026-09-06 | 2026-08-21 |
| 104 | GPT-4.1 Mini · 2-shot | 0.0605 | 0.0649 | 0.0567 | Unknown | Unknown | 2026-02-22 | 2025-04-14 |
| 105 | Llama 4 Maverick · OpenRouter · 2-shot | 0.0534 | 0.0577 | 0.0496 | $0.35 | $1.00 | 2026-02-22 | 2025-04-05 |
| 106 | Claude Haiku 4.5* · 2-shot | 0.0459 | 0.0554 | 0.0392 | Unknown | Unknown | 2026-03-08 | 2025-10-15 |
| 107 | Mistral Small 3.1 24B · OpenRouter · 2-shot | 0.0443 | 0.0511 | 0.0391 | $0.35 | $0.55 | 2026-02-22 | 2025-03-17 |
| 108 | GPT-4 Turbo · 2-shot | 0.0437 | 0.0561 | 0.0358 | Unknown | Unknown | 2026-02-22 | 2023-11-06 |
| 109 | GPT-4o · OpenRouter · 2-shot | 0.0397 | 0.0496 | 0.0331 | Unknown | Unknown | 2026-02-22 | 2023-11-06 |
| 110 | Google: Gemini 2.0 Flash · OpenRouter · 2-shot | 0.0362 | 0.0472 | 0.0294 | Unknown | Unknown | 2026-02-22 | 2025-02-05 |
| 111 | Gemma 3 27B · OpenRouter · 2-shot | 0.0341 | 0.0355 | 0.0329 | $0.08 | $0.16 | 2026-02-22 | 2025-03-12 |
| 112 | Qwen VL Max · OpenRouter · 2-shot | 0.0335 | 0.0434 | 0.0273 | Unknown | Unknown | 2026-02-22 | 2024-01-25 |
| 113 | Gemma 4 26B A4B IT · OpenRouter · 2-shot | 0.0240 | 0.0300 | 0.0200 | $0.07 | $0.20 | 2026-04-04 | 2026-04-02 |
| 114 | Qwen2.5 VL 72B Instruct · OpenRouter · 2-shot | 0.0170 | 0.0222 | 0.0138 | $0.80 | $1.00 | 2026-02-22 | 2025-01-26 |
| 115 | GPT-4.1 Nano · 2-shot | 0.0152 | 0.0174 | 0.0134 | Unknown | Unknown | 2026-02-22 | 2025-04-14 |
| 116 | GPT-4o-mini · OpenRouter · 2-shot | 0.0140 | 0.0155 | 0.0127 | $0.15 | $0.60 | 2026-02-22 | 2024-07-18 |
| 117 | GPT-4o Mini · 2-shot | 0.0126 | 0.0132 | 0.0120 | Unknown | Unknown | 2026-02-22 | 2024-07-18 |
| 118 | Llama 4 Scout · OpenRouter · 2-shot | 0.0113 | 0.0151 | 0.0090 | $0.10 | $0.30 | 2026-02-22 | 2025-04-05 |
| 119 | Mistral Large 3 2512 · OpenRouter · 2-shot | 0.0031 | 0.0029 | 0.0035 | $0.50 | $1.50 | 2026-02-22 | 2025-12-02 |
| 120 | DeepSeek R1 · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | 2025-01-20 |
| 120 | DeepSeek V3 0324 · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | $0.25 | $1.00 | 2026-02-22 | 2025-03-25 |
| 120 | Gemini 2.5 Pro Preview 3/25 · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | 2025-03-25 |
| 120 | Grok 4 · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | 2025-07-09 |
| 120 | Grok 4 Fast · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | 2025-09-25 |
| 120 | Grok 4.1 Fast · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | 2026-01-29 |
| 120 | Llama 3.2 90B Vision Instruct · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | 2024-09-25 |
| 120 | Phi 4 Multimodal Instruct · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | Feb 2025 |
| 120 | Qwen VL Plus · OpenRouter · 2-shot | 0.0000 | 0.0000 | 0.0000 | Unknown | Unknown | 2026-02-22 | 2024-01-25 |

## Caveats

* marks an image-preprocessing caveat. Claude-family images are resized and recompressed for Anthropic’s image limit. See each model’s notes below.

- GPT-6.2 Astra* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- GPT-6.3 Astra* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. High reasoning effort.
- GPT-6.2 Sol* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Claude Fable 5.2* · OpenRouter · 2-shot: Images are resized/recompressed when needed to stay below the provider request payload limit.
- Gemini 4 Neon* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Gemini 4 Carbon* · OpenRouter · 2-shot: Images are resized/recompressed when needed to stay below the provider request payload limit. Google AI Studio limits output to 32,768 tokens.
- Gemini Helium* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Claude Opus 5.5* · OpenRouter · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Claude Fable 5.1* · OpenRouter · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Gemini 4 Hydrogen* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Gemini 4 Argon* · OpenRouter · 2-shot: Images are resized/recompressed when needed to stay below the provider's request payload limit.
- Claude Opus 5* · OpenRouter · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Qwen4 Max* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Claude Fable 5* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Claude Sonnet 5.5* · OpenRouter · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Muse Ember 1.1* · OpenRouter · 2-shot: High reasoning effort via Google Vertex AI on OpenRouter. The free introductory rate runs through December 14, 2026.
- Elorian Glimpse · OpenRouter · 2-shot: Native reasoning enabled; effort controlled by provider.
- Inkling 2 Small* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Gemini 3.8 Flash* · OpenRouter · 2-shot: Images are resized/recompressed when needed to stay below the provider's request payload limit.
- Qwen4 35B A3B* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Nex-N2.6* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- DeepSeek V4.1 Flash 1214* · OpenRouter · 2-shot: Images were recompressed as JPEGs at their original pixel dimensions to meet Cloudflare’s request-size limit. High reasoning effort.
- Mistral 5 Flash* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. Max reasoning effort.
- MiniMax M4* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- MiMo V2.6 Pro · OpenRouter · 2-shot: Native reasoning enabled; reasoning effort is controlled by the provider.
- DaisyRose 27B* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. xhigh reasoning effort. Uses xhigh because the provider does not offer high.
- Claude Sonnet 5* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Mistral 5 Nano* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. Max reasoning effort.
- Claude Opus 4.7* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- GLM 5.4* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Particle-1* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Inkling 2 Mini* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- GLM 5.3 FlashX Legal* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Tencent Hy4 Flash* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. Native reasoning enabled; provider does not expose an effort selector.
- Claude Opus 4.5* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Nemotron 3.5 Super VL · OpenRouter · 2-shot: Native reasoning enabled; effort controlled by provider.
- Qwen3.8 Max (0902)* · OpenRouter · 2-shot: Images are resized/recompressed when needed to stay below the provider's request payload limit.
- Claude Opus 4.6* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Claude Haiku 5.5* · OpenRouter · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Claude Sonnet 4.6* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Step 5* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. high reasoning effort.
- Claude Opus 4.8* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit. Opus 4.8's score is depressed by unreliable line counting: it identifies most edits correctly (166 of ~200 match ground truth by text) but reports noisy line numbers that drift progressively down the page and vary between runs, so the judge rejects the matches.
- Qwen3.8 Omni Flash · OpenRouter · 2-shot: Native reasoning enabled; reasoning effort is controlled by the provider.
- Claude Opus 4.1* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Claude Sonnet 4.5* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.
- Inkling Small* · OpenRouter · 2-shot: Images are resized/recompressed when needed to meet provider request-size limits. High reasoning effort.
- DeepSeek V4 Flash Vision Exp* · OpenRouter · 2-shot: Incomplete run: 35 of 36 evaluation predictions completed; one request repeatedly timed out at the provider.
- Claude Haiku 4.5* · 2-shot: Claude results use resized/recompressed images when needed to stay below Anthropic's 5 MiB per-image limit.

## Sources

- [Raw results](https://dorrit.pairsys.ai/results.json)
- [Pricing and per-model verification/source URLs](https://dorrit.pairsys.ai/pricing.json)
- [Technical report](https://dorrit.pairsys.ai/technical-report.pdf)
- [Interactive leaderboard](https://dorrit.pairsys.ai/)
