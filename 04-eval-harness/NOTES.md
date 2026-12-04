Comparison Table:
run                                     strict    norm  format     $/1k   avg s out tok
claude-haiku-5-5_v1_run1                 98.0%   98.0%       0  $0.0377    0.67    26.0
claude-haiku-5-5_v1_run2                 98.0%   98.0%       0  $0.0383    0.58    27.2
claude-haiku-5-5_v1_run3                100.0%  100.0%       0  $0.0376    0.57    25.8
claude-haiku-5-5_v2_run1                100.0%  100.0%       0  $0.0311    0.49    10.5
claude-sonnet-5-5_v1_run1               100.0%  100.0%       0  $0.5758    0.92     8.1

I would pick Haiku and use prompt v2 (the stricter prompt "What kind of place is this? Reply with exactly one lowercase word from this list and nothing else: gym, bedroom, kitchen, beach, office.")

Haiku v2 got 50/50 images correct, had the lowest measured cost, and was the fastest. It was 18% cheaper than the average Haiku v1 run and 95% cheaper than Sonnet in this eval.

Table 4-7 in Chip Huyens AI Engineering, chapter 4, page 207 in the "Design Your Evaluation Pipeline" section discusses how many examples you need to detect differences between models. The rule is 3 x a smaller difference needs 10 x the amount of examples.

Difference you want to detect	Examples needed (95% confidence)
30%	                            ~10
10%	                            ~100
3%	                            ~1,000
1%	                            ~10,000

Following Table 4-7 guidelines, I'd need 100 examples to detect a 10 point difference. With 50 images the observed 2 point gap is a tie, so the models and prompt combos are all tied for accuracy. The cost advantage is more clear and we can say that v2 is faster than v1, although it did only run once.

v2 asked for one lowercase word, both prompts had zero recorded format violations and v2 cost less. v2 used 10.5 output tokens per image, down from 26.2 on average across three v1 runs, a 60% reduction.

In the consistency check office_o05 was the only image flagged, correct in 1 of 3 Haiku v1 runs.

To make the test better we need to add more images per category, add harder mixed-use scenes and run each model-combination prompt multiple times on the same dataset. We also need to save the raw responses so we can measure whether the strict prompt changes formatting. 