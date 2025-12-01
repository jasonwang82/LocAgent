# LocAgent: Graph-Guided LLM Agents for Code Localization

<p align="center">
   📑&nbsp; <a href="https://arxiv.org/abs/2503.09089" target="_blank">Paper</a>
   | 📊&nbsp; <a href="https://huggingface.co/datasets/czlll/Loc-Bench_V1" target="_blank">Loc-bench</a>
   | 🤗&nbsp; <a href="https://huggingface.co/czlll/Qwen2.5-Coder-7B-CL" target="_blank">Qwen2.5-Coder-7B-CL</a>
   | 🤗&nbsp; <a href="https://huggingface.co/czlll/Qwen2.5-Coder-32B-CL" target="_blank">Qwen2.5-Coder-32B-CL</a>
</p>


## ℹ️ Overview
We introduce **LocAgent**, a framework that addresses code localization through graph-based representation.
By parsing codebases into directed heterogeneous graphs, LocAgent creates a lightweight representation that captures code structures and their dependencies, enabling LLM agents to effectively search and locate relevant entities through powerful multi-hop reasoning.
 <!-- <div align="center">
  <img src="./assets/overview.png" alt="Overview" width="800">
</div> -->
![MedAgents Benchmark Overview](assets/overview.png)

## ⚙️ Setup

### Installation

1. Clone the repository:
   ```bash
   git clone git@github.com:gersteinlab/LocAgent.git
   cd LocAgent
   ```

2. Create and activate a conda environment:
   ```bash
   conda create -n locagent python=3.12
   conda activate locagent
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. (Optional) Install development dependencies for testing:
   ```bash
   pip install -r requirements-dev.txt
   ```

## 🚀 Launch LocAgent
1. (Optional but recommended) Parse the codebase for each issue in the benchmark to generate graph indexes in batch.
   ```
   python dependency_graph/batch_build_graph.py \
         --dataset 'czlll/Loc-Bench_V1' \
         --split 'test' \
         --num_processes 50 \
         --download_repo
   ```
   - `dataset`: select the benchmark (by default it will be `SWE-Bench_Lite`); you can choose from `['czlll/SWE-bench_Lite', 'czlll/Loc-Bench_V1']`(adapted for code localization) and SWE-bench series datasets like `['princeton-nlp/SWE-bench_Lite', 'princeton-nlp/SWE-bench_Verified', 'princeton-nlp/SWE-bench']`
   - `repo_path`: the directory where you plan to pull or have already pulled the codebase
   - `index_dir`: the base directory where the generated graph index will be saved
   - `download_repo`: whether to download the codebase to `repo_path` before indexing

2. Export the directory of the graph indexes and the BM25 sparse index. If not generated in advance, the graph index will be generated during the localization process.
   ```
   export GRAPH_INDEX_DIR='{INDEX_DIR}/{DATASET_NAME}/graph_index_v2.3'
   export BM25_INDEX_DIR='{INDEX_DIR}/{DATASET_NAME}/BM25_index'
   ```

2. Run the script `scripts/run_lite.sh` to lauch LocAgent.
   ```
   python auto_search_main.py \
      --dataset 'czlll/SWE-bench_Lite' \
      --split 'test' \
      --model 'azure/gpt-4o' \
      --localize \
      --merge \
      --output_folder $result_path/location \
      --eval_n_limit 300 \
      --num_processes 50 \
      --use_function_calling \
      --simple_desc
   ```
   - `localize`: set to start the localization process
   - `merge`: merge the result of multiple samples
   - `use_function_calling`: enable function calling features of LLMs. If disabled, codeact will be used to support function calling
   -  `simple_desc`: use simplified function descriptions due to certain LLM limitations. Set to False for better performance when using Claude.

3. Evaluation
   After localization, the results will be saved in a JSONL file. You can evaluate them using `evaluation.eval_metric.evaluate_results`. Refer to `evaluation/run_evaluation.ipynb` for a demonstration.

## 🧪 Testing

LocAgent includes a comprehensive test suite to ensure code quality and reliability.

### Running Tests

1. Install development dependencies:
   ```bash
   pip install -r requirements-dev.txt
   ```

2. Run all tests:
   ```bash
   pytest
   ```

3. Run tests with coverage:
   ```bash
   pytest --cov=. --cov-report=html
   ```

4. Run specific test categories:
   ```bash
   # Run only unit tests
   pytest -m unit

   # Run only integration tests
   pytest -m integration

   # Run tests for a specific module
   pytest tests/test_build_graph.py
   ```

### Test Structure

- `tests/test_build_graph.py` - Tests for dependency graph construction
- `tests/test_utils.py` - Tests for utility functions
- `tests/test_retriever.py` - Tests for code retrieval functions
- `tests/conftest.py` - Shared test fixtures and configuration

## 🛠️ Development

### Project Structure

```
LocAgent/
├── auto_search_main.py          # Main entry point for code localization
├── dependency_graph/            # Dependency graph construction
│   ├── build_graph.py          # Core graph building logic
│   ├── batch_build_graph.py    # Batch processing for multiple repos
│   └── traverse_graph.py       # Graph traversal utilities
├── plugins/                     # Plugin modules
│   └── location_tools/         # Code location tools
│       ├── repo_ops/           # Repository operations
│       ├── retriever/          # Code retrieval (BM25, fuzzy search)
│       └── utils/              # Utility functions
├── repo_index/                  # Repository indexing
├── evaluation/                  # Evaluation metrics and scripts
├── util/                        # General utilities
└── tests/                       # Test suite
```

### Environment Variables

Before running LocAgent, set the following environment variables:

```bash
export GRAPH_INDEX_DIR='/path/to/graph/indexes'
export BM25_INDEX_DIR='/path/to/bm25/indexes'
```

These directories will store the pre-computed indexes for faster processing.

## 🔍 How It Works

LocAgent works in three main stages:

1. **Repository Parsing**: Analyzes the codebase to build a directed heterogeneous graph representing code structure and dependencies
2. **Code Localization**: Uses LLM agents with graph-guided search to locate relevant code entities
3. **Result Ranking**: Ranks and merges results from multiple search attempts

The graph representation includes:
- **Nodes**: directories, files, classes, and functions
- **Edges**: contains, imports, invokes, and inherits relationships

## 📝 Examples

### Basic Usage

```python
from dependency_graph.build_graph import build_graph
import networkx as nx

# Build dependency graph for a repository
repo_path = "/path/to/repository"
graph = build_graph(repo_path, global_import=True)

# Query the graph
file_nodes = [n for n, d in graph.nodes(data=True) if d.get('type') == 'file']
print(f"Found {len(file_nodes)} files")
```

### Running Localization on Custom Dataset

```python
python auto_search_main.py \
    --dataset 'your/dataset' \
    --split 'test' \
    --model 'azure/gpt-4o' \
    --localize \
    --output_folder ./results \
    --num_processes 10
```

## 🐛 Troubleshooting

### Common Issues

1. **Graph index not found**: Make sure `GRAPH_INDEX_DIR` is set and run `batch_build_graph.py` first
2. **BM25 index missing**: Set `BM25_INDEX_DIR` or generate indexes using `build_bm25_index.py`
3. **Memory issues**: Reduce `num_processes` or process smaller batches
4. **Import errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`

## 📑 Cite Us

   ```
  @article{chen2025locagent,
  title={LocAgent: Graph-Guided LLM Agents for Code Localization},
  author={Chen, Zhaoling and Tang, Xiangru and Deng, Gangda and Wu, Fang and Wu, Jialong and Jiang, Zhiwei and Prasanna, Viktor and Cohan, Arman and Wang, Xingyao},
  journal={arXiv preprint arXiv:2503.09089},
  year={2025}
  }
   ```
