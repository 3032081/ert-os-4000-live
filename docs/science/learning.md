# Learning from drilling results (DRILL)

Owner's request, 2027-01-01, 23:47: the program shall learn from its own work. It learns only from what the user found, never from its own guesses: a program that takes its guesses for truth makes its faults firmer.

A result holds: target, found or not, what and at what depth, which methods had shown it (yes or no), the probability of the network, the kind of work, and whether the readings were real or simulated. The two kinds are counted apart; a simulated result never changes anything for a real survey.

**Weight of a method** for one kind of work: it was right when its yes or no was the same as the result. With `c` right of `n`:

    p = (c + 0.7 · 6) / (n + 6)        w = ln(p / (1 − p)) / ln(0.7 / 0.3),   0.1 ≤ w ≤ 3

Without results p = 0.7 and w = 1, as before. The start of 70% counted as six results is our choice: a few results move the weight a little, ten or more decide it. The joint analysis (FUSE) takes the weighted mean inside each family and of the families.

**Network**: P' = 1 / (1 + e^−(ln(P / (1 − P)) + b)). b is the value that explains the results best, with a normal prior of mean 0 and width 1 (Newton steps).

**Limits.** People drill where the program points, so places where it saw nothing are seldom checked: what it misses stays unknown. Results of one site are not independent. Under ten results the weights are a first estimate; the window says so. Test: `tests/drill.py`.

# Learning the kinds of soil (BASE)

Owner's request, 2027-01-02, 00:21. Every soil that the user agrees to or chooses is recorded with three figures of its readings (logarithms): the middle of the shortest readings, how much the deepest differ from them, how uneven the shortest are. One entry for a place of about 200 m. A choice by hand counts whole, an agreed suggestion half, because it is partly the program's own guess.

Each kind starts from its published range (middle and width), counted as four places. Recorded places move middle and width (weighted mean and variance). The old score of a kind is multiplied by the ratio of the new bell curve to the starting one, with limits: the value itself from e^-4 to e^1.5, the other two e^±0.25, and up to 1.5 times for a kind that was met often. A kind without a place keeps its old score exactly, and so does everything until a first place is recorded.

Simulated and real surveys are apart. The contact values of the electrodes are not learned, because they are simulated until a device sends them. Limits: soil moisture changes resistivity with the season, so the same field can read differently in summer; the ranges of the kinds overlap, so the result stays a suggestion and never a proof. Test: `tests/base_soil.py`.
