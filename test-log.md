# Test log

| Test # | Input | Expected | Actual (Pass/Fail) | Notes |
|---|---|---|---|---|
| 1 | Normal: DBMS, Keys | Valid MCQs from selected facts |  |  |
| 2 | Normal: OS, Scheduling | Valid MCQs from selected facts |  |  |
| 3 | Normal: Networks, Protocols | Valid MCQs from selected facts |  |  |
| 4 | Difficulty filter: Hard | Only Hard facts used |  |  |
| 5 | Take quiz and download CSV | Correct score; CSV has 11 columns |  |  |
| 6 | Very short fact: RAM is volatile. | Valid MCQ or rejected with reason |  |  |
| 7 | Contradicting TCP facts (Edge Test) | Each follows its own fact; reviewer flags the false one |  |  |
| 8 | Empty file | Clear error |  |  |
| 9 | Wrong columns (a,b,c) | Missing columns error |  |  |
| 10 | Header row only | No data rows error |  |  |
