
## Team Members:
Christopher Nikolay Jordan, Viktor Akhonen,Seamus Brennan 

## Task 1:
The screenshots of running the agent are listed in the file.
We were told not to modify anything, and the files seem to be correct.
There are screenshots of the individual files. 
But they also exist in the output_demo area and the associated task folder
The base agents running instructions are identintical to a standard install. Detailed in RUN_GUIDE.md


## Task 2:
Both parts have been completed to the best of our ability.

### Task 2 P1
Was tested using.
python3 -m dbagent.three_nf_cli --input examples/normalization_case.json --task violations
The associated screenshots are in the Task2 Folder.

### Task 2 P2
Was tested using.
python3 -m dbagent.three_nf_cli --input examples/normalization_case.json --task decompose
python3 -m unittest discover -s tests -v
The associated screenshots are in the Task2 Folder.

Test_normilization_student.py was modified for 3 additional tests related to test 
3NF violation, synthesis, and preservation
normilization.py was updated for the actual code that performs the 3nf functions for both part 1 and 2