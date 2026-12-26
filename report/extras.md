# Decision checks and bonus

## Night margin by store

```
                    orders       var     store  cm_po  orders_per_night
city      store_id                                                     
Bengaluru SBEN00      2517  122847.4  128800.0   -2.4              44.9
          SBEN01      2588  129436.6  128800.0    0.2              46.2
          SBEN02      2494  121944.4  128800.0   -2.7              44.5
          SBEN03      2471  123155.9  128800.0   -2.3              44.1
Gurugram  SGUR00      1269   61383.4  128800.0  -53.1              22.7
          SGUR01      1340   61363.2  128800.0  -50.3              23.9
          SGUR02      1308   64565.2  128800.0  -49.1              23.4
          SGUR03      1322   62508.3  128800.0  -50.1              23.6
Hyderabad SHYD00      1260   60986.5  128800.0  -53.8              22.5
          SHYD01      1263   62729.8  128800.0  -52.3              22.6
          SHYD02      1240   61779.4  128800.0  -54.0              22.1
          SHYD03      1298   65808.0  128800.0  -48.5              23.2
Mumbai    SMUM00      2169  106967.3  128800.0  -10.1              38.7
          SMUM01      2248  106810.3  128800.0   -9.8              40.1
          SMUM02      2311  114261.8  128800.0   -6.3              41.3
          SMUM03      2245  102739.1  128800.0  -11.6              40.1
```

## Scenario: every user on control terms (8 weeks)

```
           orders  margin_total  margin_po  extra_fee_to_break_even
city                                                               
Bengaluru  9552.4       75430.2        7.9                      0.0
Gurugram   4726.7     -226502.3      -47.9                     47.9
Hyderabad  4809.4     -210871.1      -43.8                     43.8
Mumbai     8220.5       -6085.7       -0.7                      0.7
```

Total: orders 27,309, margin Rs -368,029

## Scenario: every user on free_delivery terms (8 weeks)

```
            orders  margin_total  margin_po  extra_fee_to_break_even
city                                                                
Bengaluru  10577.9     -109313.7      -10.3                     10.3
Gurugram    5760.8     -304977.0      -52.9                     52.9
Hyderabad   5312.8     -316978.2      -59.7                     59.7
Mumbai      9709.8     -161126.2      -16.6                     16.6
```

Total: orders 31,361, margin Rs -892,395

## Weekly night trend

```
            orders  users  margin_po
week                                
2026-09-28    3946   3191      -19.0
2026-10-05    3766   3128      -19.1
2026-10-12    3791   3099      -19.4
2026-10-19    3560   2989      -23.8
2026-10-26    3538   2961      -23.7
2026-11-02    3637   3031      -21.4
2026-11-09    3567   2932      -23.6
2026-11-16    3538   2959      -22.7
```

## Weekly night customers by group

```
experiment_group  control  free_delivery
week                                    
2026-09-28           1382           1809
2026-10-05           1410           1718
2026-10-12           1481           1618
2026-10-19           1410           1579
2026-10-26           1418           1543
2026-11-02           1440           1591
2026-11-09           1415           1517
2026-11-16           1498           1461
```

## Week-1 night cohort (3191 users): % ordering at night in each week

```
week
2026-09-28    100.0
2026-10-05     34.0
2026-10-12     33.2
2026-10-19     31.8
2026-10-26     31.6
2026-11-02     32.3
2026-11-09     31.5
2026-11-16     31.8
```

## Bonus: day orders, night users vs others

```
             users  day_orders_per_week_before   after
night users   8968                      0.4317  0.4299
others       33032                      0.4249  0.4297
```

Difference in change: -0.0066 day orders per user per week (95% CI -0.0143 to 0.0010). Observational: users chose to order at night.