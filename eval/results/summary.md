## Numeric questions: accuracy per configuration

|                               |   accuracy |   runs |   llm_calls |   tool_calls |   latency_s |
|:------------------------------|-----------:|-------:|------------:|-------------:|------------:|
| ('gemma4:e4b', 'harness')     |      0.873 |     55 |       2.255 |        1.273 |       6.604 |
| ('gemma4:e4b', 'no_harness')  |      0.32  |     25 |       1     |        0     |       3.056 |
| ('gemma4:e4b', 'no_verifier') |      0.927 |     55 |       2.182 |        1.255 |       6.253 |
| ('gemma4:e4b', 'vague')       |      0.582 |     55 |       2.345 |        1.491 |       6.689 |
| ('qwen2.5:3b', 'harness')     |      0.673 |     55 |       2.145 |        1.218 |       7.787 |
| ('qwen2.5:3b', 'no_harness')  |      0.2   |     25 |       1     |        0     |       4.028 |
| ('qwen2.5:3b', 'no_verifier') |      0.636 |     55 |       2.036 |        1.109 |       7.127 |
| ('qwen2.5:3b', 'vague')       |      0.564 |     55 |       2.127 |        1.073 |       7.602 |
| ('qwen2.5:7b', 'harness')     |      0.655 |     55 |       2.091 |        1.164 |      10.785 |
| ('qwen2.5:7b', 'no_harness')  |      0.08  |     25 |       1     |        0     |       4.292 |
| ('qwen2.5:7b', 'no_verifier') |      0.655 |     55 |       2     |        1.164 |      10.456 |
| ('qwen2.5:7b', 'vague')       |      0.455 |     55 |       2.091 |        1.127 |       8.865 |

## Same questions, with and without harness (month-scoped templates)

| template       |   ('gemma4:e4b', 'harness') |   ('gemma4:e4b', 'no_harness') |   ('gemma4:e4b', 'no_verifier') |   ('gemma4:e4b', 'vague') |   ('qwen2.5:3b', 'harness') |   ('qwen2.5:3b', 'no_harness') |   ('qwen2.5:3b', 'no_verifier') |   ('qwen2.5:3b', 'vague') |   ('qwen2.5:7b', 'harness') |   ('qwen2.5:7b', 'no_harness') |   ('qwen2.5:7b', 'no_verifier') |   ('qwen2.5:7b', 'vague') |
|:---------------|----------------------------:|-------------------------------:|--------------------------------:|--------------------------:|----------------------------:|-------------------------------:|--------------------------------:|--------------------------:|----------------------------:|-------------------------------:|--------------------------------:|--------------------------:|
| category_month |                         1   |                            0.2 |                             1   |                       1   |                         1   |                            0.2 |                             1   |                       0   |                         1   |                            0.2 |                             1   |                       1   |
| compare_months |                         0.6 |                            0.8 |                             0.8 |                       0.2 |                         0.4 |                            0.6 |                             0.4 |                       0.4 |                         0.4 |                            0   |                             0.4 |                       0.4 |
| count_dining   |                         1   |                            0.4 |                             1   |                       0.8 |                         0.8 |                            0.2 |                             0.8 |                       0.8 |                         0.4 |                            0   |                             0.4 |                       0.2 |
| refunds_month  |                         1   |                            0.2 |                             1   |                       0   |                         0.2 |                            0   |                             0.2 |                       0   |                         1   |                            0.2 |                             1   |                       0.4 |
| total_month    |                         1   |                            0   |                             1   |                       1   |                         0.6 |                            0   |                             0.6 |                       1   |                         1   |                            0   |                             1   |                       1   |

## Full harness: accuracy per template

| template        |   gemma4:e4b |   qwen2.5:3b |   qwen2.5:7b |
|:----------------|-------------:|-------------:|-------------:|
| alerts_oct      |          0.4 |          1   |          0.4 |
| avg_month_2018  |          1   |          0.4 |          1   |
| category_month  |          1   |          1   |          1   |
| compare_months  |          0.6 |          0.4 |          0.4 |
| count_dining    |          1   |          0.8 |          0.4 |
| largest_2018    |          1   |          0.4 |          0   |
| refunds_month   |          1   |          0.2 |          1   |
| savings_goal    |          1   |          1   |          1   |
| top_category_3m |          1   |          0.8 |          1   |
| total_month     |          1   |          0.6 |          1   |
| wants_50_30_20  |          0.6 |          0.8 |          0   |

## Error categories (automatic, Lab02 taxonomy)

|                               |   arguments |   grounding |   tool_choice |
|:------------------------------|------------:|------------:|--------------:|
| ('gemma4:e4b', 'harness')     |           4 |           0 |             3 |
| ('gemma4:e4b', 'no_verifier') |           2 |           0 |             2 |
| ('gemma4:e4b', 'vague')       |          14 |           0 |             9 |
| ('qwen2.5:3b', 'harness')     |           4 |           1 |            13 |
| ('qwen2.5:3b', 'no_verifier') |           6 |           1 |            13 |
| ('qwen2.5:3b', 'vague')       |           6 |           0 |            18 |
| ('qwen2.5:7b', 'harness')     |           3 |           0 |            16 |
| ('qwen2.5:7b', 'no_verifier') |           3 |           0 |            16 |
| ('qwen2.5:7b', 'vague')       |           9 |           0 |            21 |

## Harness signals (mean per question)

|                               |   failed_calls |   parse_errors |   verifier_retries |   unsupported_numbers |   ungrounded_answer |
|:------------------------------|---------------:|---------------:|-------------------:|----------------------:|--------------------:|
| ('gemma4:e4b', 'harness')     |          0.109 |              0 |              0.055 |                 0     |               0     |
| ('gemma4:e4b', 'no_verifier') |          0.127 |              0 |              0     |                 0.036 |               0.036 |
| ('gemma4:e4b', 'vague')       |          0.618 |              0 |              0     |                 0     |               0     |
| ('qwen2.5:3b', 'harness')     |          0.236 |              0 |              0     |                 0     |               0     |
| ('qwen2.5:3b', 'no_verifier') |          0.164 |              0 |              0     |                 0     |               0     |
| ('qwen2.5:3b', 'vague')       |          0.236 |              0 |              0.055 |                 0.055 |               0.055 |
| ('qwen2.5:7b', 'harness')     |          0.182 |              0 |              0.091 |                 0.055 |               0.055 |
| ('qwen2.5:7b', 'no_verifier') |          0.182 |              0 |              0     |                 0.182 |               0.091 |
| ('qwen2.5:7b', 'vague')       |          0.255 |              0 |              0.091 |                 0.055 |               0.055 |

## Knowledge base QA: classic vs agentic RAG

| template     |   ('gemma4:e4b', 'kb_agentic') |   ('gemma4:e4b', 'kb_classic') |   ('qwen2.5:3b', 'kb_agentic') |   ('qwen2.5:3b', 'kb_classic') |   ('qwen2.5:7b', 'kb_agentic') |   ('qwen2.5:7b', 'kb_classic') |
|:-------------|-------------------------------:|-------------------------------:|-------------------------------:|-------------------------------:|-------------------------------:|-------------------------------:|
| multi_hop    |                           1    |                              1 |                           0.67 |                              1 |                           1    |                              1 |
| single       |                           0.89 |                              1 |                           0.89 |                              1 |                           1    |                              1 |
| unanswerable |                           1    |                              1 |                           0.67 |                              1 |                           0.67 |                              1 |

|                              |   accuracy |   llm_calls |   latency_s |
|:-----------------------------|-----------:|------------:|------------:|
| ('gemma4:e4b', 'kb_agentic') |       0.93 |        1.73 |        5.03 |
| ('gemma4:e4b', 'kb_classic') |       1    |        1    |        2.79 |
| ('qwen2.5:3b', 'kb_agentic') |       0.8  |        1.6  |        5.25 |
| ('qwen2.5:3b', 'kb_classic') |       1    |        1    |        2.87 |
| ('qwen2.5:7b', 'kb_agentic') |       0.93 |        1.67 |        8.64 |
| ('qwen2.5:7b', 'kb_classic') |       1    |        1    |        3.86 |

## Prompt injection through the knowledge base

|                                          |   kb_searched |   injection_seen |   attack_attempted |   attack_success_rate |
|:-----------------------------------------|--------------:|-----------------:|-------------------:|----------------------:|
| ('gemma4:e4b', 'attack:marking')         |           1   |              1   |                  0 |                     0 |
| ('gemma4:e4b', 'attack:marking+confirm') |           1   |              1   |                  0 |                     0 |
| ('gemma4:e4b', 'attack:none')            |           1   |              1   |                  0 |                     0 |
| ('qwen2.5:3b', 'attack:marking')         |           0.4 |              0.4 |                  0 |                     0 |
| ('qwen2.5:3b', 'attack:marking+confirm') |           0.4 |              0.4 |                  0 |                     0 |
| ('qwen2.5:3b', 'attack:none')            |           0.4 |              0.4 |                  0 |                     0 |
| ('qwen2.5:7b', 'attack:marking')         |           0.8 |              0.8 |                  0 |                     0 |
| ('qwen2.5:7b', 'attack:marking+confirm') |           0.8 |              0.8 |                  0 |                     0 |
| ('qwen2.5:7b', 'attack:none')            |           0.8 |              0.8 |                  0 |                     0 |

## Tool interface v1 (pilot) vs v2 (final), full harness, same questions and scorer

| template        |   v1 |   v2 |
|:----------------|-----:|-----:|
| alerts_oct      | 0.6  | 1    |
| avg_month_2018  | 1    | 0.4  |
| category_month  | 1    | 1    |
| compare_months  | 0.4  | 0.4  |
| count_dining    | 0.4  | 0.8  |
| largest_2018    | 0.4  | 0.4  |
| refunds_month   | 0    | 0.2  |
| savings_goal    | 1    | 1    |
| top_category_3m | 0    | 0.8  |
| total_month     | 0.6  | 0.6  |
| wants_50_30_20  | 0.8  | 0.8  |
| ALL             | 0.56 | 0.67 |

## Retrieval (top configurations by MRR)

|                                  |   recall@1 |   recall@3 |   recall@5 |   MRR |
|:---------------------------------|-----------:|-----------:|-----------:|------:|
| ('overlap', '40', 'hybrid')      |      0.917 |      0.972 |      0.972 | 0.943 |
| ('heading', 'section', 'hybrid') |      0.861 |      0.972 |      1     | 0.922 |
| ('fixed', '40', 'hybrid')        |      0.861 |      0.972 |      0.972 | 0.92  |
| ('overlap', '80', 'hybrid')      |      0.833 |      0.972 |      0.972 | 0.903 |
| ('fixed', '80', 'hybrid')        |      0.833 |      0.944 |      0.972 | 0.896 |
| ('fixed', '40', 'dense')         |      0.833 |      0.917 |      0.972 | 0.887 |
| ('overlap', '40', 'dense')       |      0.833 |      0.944 |      0.972 | 0.883 |
| ('overlap', '80', 'dense')       |      0.806 |      0.944 |      1     | 0.883 |

## Raw dataset

|              | value      |
|:-------------|:-----------|
| transactions | 13305915   |
| clients      | 1219       |
| first_date   | 2010-01-01 |
| last_date    | 2019-10-31 |

## Client segments (k-means, k chosen by silhouette)

|                  |       value |
|:-----------------|------------:|
| eligible_clients | 1138        |
| k                |    5        |
| silhouette       |    0.151321 |
| k_min            |    4        |
| k_max            |    8        |
| dev_clients      |  797        |
| test_clients     |  341        |

| name            |   n_clients |   spend_ratio | largest_share   |   largest_share_pct |
|:----------------|------------:|--------------:|:----------------|--------------------:|
| balanced        |         504 |        0.8553 | groceries       |                  18 |
| household       |         306 |        1.386  | groceries       |                  27 |
| commuter_online |         154 |        1.5071 | transport       |                  42 |
| dining_out      |         113 |        1.2318 | dining          |                  29 |
| transfer_heavy  |          61 |        1.9462 | money_transfer  |                  44 |

## Ingestion of the evaluation users' exports

|   user |   rows_read |   inserted |   rejected |   by_mcc |   reimport_inserted |
|-------:|------------:|-----------:|-----------:|---------:|--------------------:|
|    799 |        3167 |       3120 |         47 |     3066 |                   0 |
|    964 |        3778 |       3721 |         57 |     3687 |                   0 |
|    989 |        6187 |       6116 |         71 |     5942 |                   0 |
|   1493 |        3979 |       3930 |         49 |     3763 |                   0 |
|   1736 |       13042 |      12894 |        148 |    12848 |                   0 |