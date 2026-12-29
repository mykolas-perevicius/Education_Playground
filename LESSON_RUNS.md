# Lesson run results

Tested from a fresh Python 3.12 environment on Linux with CPU packages, including TensorFlow CPU, XGBoost CPU and a separate CPU PyTorch check. Each notebook got a fresh Python kernel and temporary working directory. The limits were 100 seconds per cell, 180 seconds per notebook and 10 seconds per script. No notebook outputs were written back.

**Pass** means the default runnable cells or script finished without an uncaught exception. The notes distinguish optional work, unfinished exercises and reference material. No default run needs a paid account, API key or GPU. Shell lessons assume Bash and common Unix utilities. Live services, remote Git operations, interactive debugger sessions, container startup and GPU training were outside the test.

To repeat the pull request check in a fresh environment, install `nbclient nbformat ipykernel` with pip and run `python scripts/check_lessons.py`. This checks 20 notebooks and every Python file in `beginner_scripts`. For the full lesson dependencies see `requirements.txt`. Build the site separately with `jupyter-book<2` and `jupyter-book build .`.

## Notebooks

| File | First check | Current default | Notes |
| --- | --- | --- | --- |
| `00_calibration_test.ipynb` | Fail | Pass | Unfinished class, decorator and generator tests now wait for the learner. |
| `easy/01_introduction_to_python.ipynb` | Pass | Pass |  |
| `easy/02_variables_and_data_types.ipynb` | Pass | Pass |  |
| `easy/03_basic_operations_and_conditionals.ipynb` | Fail | Pass | The invalid indentation example is commented out. |
| `easy/04_intro_to_ai_and_ml.ipynb` | Pass | Pass |  |
| `easy/05_computing_fundamentals.ipynb` | Fail | Pass | Handles emoji with multiple Unicode code points. |
| `easy/06_project_ideas.ipynb` | Pass | Pass |  |
| `hard/01_advanced_functions_and_decorators.ipynb` | Pass | Pass |  |
| `hard/02_generators_and_iterators.ipynb` | Pass | Pass |  |
| `hard/03_algorithms_and_complexity.ipynb` | Fail | Pass | Directed graph endpoints and recursion depth fixed. |
| `hard/04_deep_learning_and_neural_networks.ipynb` | Fail | Pass | Runs on bundled digits. Set USE_MNIST or PRETRAINED for optional downloads. Full training takes longer. |
| `hard/05_advanced_ml_and_nlp.ipynb` | Fail | Pass | Builds the LSTM before counting its parameters. |
| `hard/06_computer_systems_and_theory.ipynb` | Fail | Pass | Worker processes can now use functions defined in a notebook. |
| `hard/07_project_ideas.ipynb` | Pass | Pass |  |
| `hard/08_classic_problems.ipynb` | Pass | Pass |  |
| `hard/09_ctf_challenges.ipynb` | Fail | Pass | The sample image now has room for the example text. |
| `hard/10_performance_computing.ipynb` | Pass | Pass | Network benchmark needs internet for meaningful results. Offline requests return zero bytes. |
| `hard/11_cuda_and_parallel_computing.ipynb` | Pass | Pass | CPU fallback tested with and without PyTorch. CUDA examples need compatible NVIDIA hardware and packages. |
| `medium/01_functions_and_modules.ipynb` | Pass | Pass |  |
| `medium/02_data_structures.ipynb` | Pass | Pass |  |
| `medium/03_classes_and_oop.ipynb` | Pass | Pass |  |
| `medium/04_machine_learning_basics.ipynb` | Pass | Pass |  |
| `medium/05_data_analysis_with_pandas.ipynb` | Fail | Pass | Updated obsolete pandas fill and date frequency calls. |
| `medium/06_algorithms_and_problem_solving.ipynb` | Pass | Pass |  |
| `medium/07_project_ideas.ipynb` | Pass | Pass | Starter code only. Fetching live prices requires internet. |
| `solutions/easy_solutions.ipynb` | Pass | Pass |  |
| `solutions/hard_solutions.ipynb` | Download | Pass | Set RUN_CIFAR for the optional CIFAR-10 download and long training run. |
| `solutions/medium_solutions.ipynb` | Pass | Pass |  |
| `solutions/tools_solutions.ipynb` | Reading | Reading | No executable cells. |
| `tools/01_shell_basics.ipynb` | Shell error | Pass | Counts local files without scanning the parent directory. |
| `tools/02_command_line_tools.ipynb` | Shell error | Pass | Fixed awk quoting. Uses a temporary practice folder. |
| `tools/03_git_essentials.ipynb` | Manual review | Pass | Git version check runs. Commands that change settings, history or remotes are terminal examples. Remote access may require authentication. |
| `tools/04_text_editors.ipynb` | Pass | Pass |  |
| `tools/05_build_systems_cicd.ipynb` | Reading | Reading | No executable cells. |
| `tools/06_debugging_profiling.ipynb` | Fail | Pass | Shows the expected error and leaves interactive debugging opt-in. |
| `tools/07_security_essentials.ipynb` | Fail | Pass | Local examples only. A real service needs its own configuration and keys. |
| `tools/08_package_management.ipynb` | No-op | Pass | Writes an example requirements file without overwriting the project dependencies. |
| `tools/09_ssh_remote_systems.ipynb` | Reading | Reading | No executable cells. SSH practice requires access to a host. |
| `tools/10_docker_containers.ipynb` | No-op | Pass | Creates example project files. Running containers requires Docker and image downloads. |

## Beginner scripts

The two interactive lessons ran both with fictional input and with closed stdin. Each exercise prints instructions. The two helper modules were also run directly.

| File | First check | Current | Notes |
| --- | --- | --- | --- |
| `beginner_scripts/10_conditionals_and_while_loops.py` | Pass | Pass |  |
| `beginner_scripts/10_conditionals_and_while_loopstodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/1_hello_world.py` | Pass | Pass |  |
| `beginner_scripts/2_variables_and_types.py` | Pass | Pass |  |
| `beginner_scripts/2_variables_and_typestodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/3_string_manipulation.py` | Fail on EOF | Pass | Interactive input or terminal instructions |
| `beginner_scripts/3_string_manipulationtodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/4_basic_math.py` | Fail on EOF | Pass | Interactive input or terminal instructions |
| `beginner_scripts/4_basic_mathtodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/5_lists_and_dicts.py` | Pass | Pass |  |
| `beginner_scripts/5_lists_and_dictstodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/6_lists_and_dicts_methods.py` | Pass | Pass |  |
| `beginner_scripts/6_lists_and_dicts_methodstodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/7_imports.py` | Fail | Pass | Missing local module supplied |
| `beginner_scripts/7_importstodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/8_error_handling.py` | Fail | Pass | Shows all three expected errors with hints |
| `beginner_scripts/8_error_handlingtodo.py` | Fail | Pass | Shows all three expected errors with hints |
| `beginner_scripts/9_indexing_and_for_loops.py` | Pass | Pass |  |
| `beginner_scripts/9_indexing_and_for_loopstodo.py` | Pass | Pass | Exercise prompt |
| `beginner_scripts/importable_stuff.py` | Added | Pass | Import helper for lesson 7 |
| `beginner_scripts/interest.py` | Added | Pass | Import helper for lesson 7 |
