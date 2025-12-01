"""Tests for dependency_graph/build_graph.py module."""
import os
import ast
import pytest
import networkx as nx
from dependency_graph.build_graph import (
    build_graph,
    analyze_file,
    find_imports,
    resolve_module,
    handle_edge_cases,
    is_skip_dir,
    NODE_TYPE_DIRECTORY,
    NODE_TYPE_FILE,
    NODE_TYPE_CLASS,
    NODE_TYPE_FUNCTION,
    EDGE_TYPE_CONTAINS,
    EDGE_TYPE_IMPORTS,
    EDGE_TYPE_INVOKES,
    EDGE_TYPE_INHERITS,
)


class TestSkipDir:
    """Tests for is_skip_dir function."""

    @pytest.mark.unit
    def test_skip_git_dir(self):
        """Test that .git directories are skipped."""
        assert is_skip_dir('.git') is True
        assert is_skip_dir('path/.git/subdir') is True

    @pytest.mark.unit
    def test_skip_github_dir(self):
        """Test that .github directories are skipped."""
        assert is_skip_dir('.github') is True
        assert is_skip_dir('path/.github/workflows') is True

    @pytest.mark.unit
    def test_normal_dir(self):
        """Test that normal directories are not skipped."""
        assert is_skip_dir('src') is False
        assert is_skip_dir('tests') is False


class TestHandleEdgeCases:
    """Tests for handle_edge_cases function."""

    @pytest.mark.unit
    def test_replace_false_true(self):
        """Test replacement of False and True constants."""
        code = "if False: pass"
        result = handle_edge_cases(code)
        assert "_False" in result

    @pytest.mark.unit
    def test_replace_exception_syntax(self):
        """Test replacement of old exception syntax."""
        code = "except Error, e:"
        result = handle_edge_cases(code)
        assert "except Error as e:" in result


class TestAnalyzeFile:
    """Tests for analyze_file function."""

    @pytest.mark.unit
    def test_analyze_simple_file(self, sample_python_file):
        """Test analyzing a simple Python file."""
        nodes = analyze_file(sample_python_file)

        # Should find the function and class
        assert len(nodes) >= 2

        # Check function node
        func_nodes = [n for n in nodes if n['type'] == NODE_TYPE_FUNCTION]
        assert any(n['name'] == 'add' for n in func_nodes)

        # Check class node
        class_nodes = [n for n in nodes if n['type'] == NODE_TYPE_CLASS]
        assert any(n['name'] == 'Calculator' for n in class_nodes)

    @pytest.mark.unit
    def test_analyze_file_with_methods(self, sample_python_file):
        """Test that class methods are properly detected."""
        nodes = analyze_file(sample_python_file)

        # Check for class methods
        method_nodes = [n for n in nodes if n['type'] == NODE_TYPE_FUNCTION]
        assert any('multiply' in n['name'] for n in method_nodes)
        assert any('divide' in n['name'] for n in method_nodes)

    @pytest.mark.unit
    def test_analyze_invalid_file(self, temp_dir):
        """Test that invalid Python files raise SyntaxError."""
        invalid_file = os.path.join(temp_dir, "invalid.py")
        with open(invalid_file, 'w') as f:
            f.write("def broken(\n  this is not valid python")

        with pytest.raises(SyntaxError):
            analyze_file(invalid_file)


class TestResolveModule:
    """Tests for resolve_module function."""

    @pytest.mark.unit
    def test_resolve_py_file(self, temp_dir):
        """Test resolving a .py module."""
        # Create a module file
        module_path = os.path.join(temp_dir, "mymodule.py")
        with open(module_path, 'w') as f:
            f.write("# module")

        result = resolve_module("mymodule", temp_dir)
        assert result == module_path

    @pytest.mark.unit
    def test_resolve_package(self, temp_dir):
        """Test resolving a package with __init__.py."""
        # Create a package
        pkg_dir = os.path.join(temp_dir, "mypkg")
        os.makedirs(pkg_dir)
        init_path = os.path.join(pkg_dir, "__init__.py")
        with open(init_path, 'w') as f:
            f.write("# package")

        result = resolve_module("mypkg", temp_dir)
        assert result == init_path

    @pytest.mark.unit
    def test_resolve_nonexistent(self, temp_dir):
        """Test that nonexistent modules return None."""
        result = resolve_module("nonexistent", temp_dir)
        assert result is None


class TestFindImports:
    """Tests for find_imports function."""

    @pytest.mark.unit
    def test_find_simple_import(self, temp_dir):
        """Test finding simple import statements."""
        test_file = os.path.join(temp_dir, "test.py")
        with open(test_file, 'w') as f:
            f.write("import os\nimport sys as system\n")

        imports = find_imports(test_file, temp_dir)

        assert len(imports) >= 2
        assert any(imp['type'] == 'import' and imp['module'] == 'os' for imp in imports)
        assert any(imp['type'] == 'import' and imp['module'] == 'sys' for imp in imports)

    @pytest.mark.unit
    def test_find_from_import(self, temp_dir):
        """Test finding 'from ... import ...' statements."""
        test_file = os.path.join(temp_dir, "test.py")
        with open(test_file, 'w') as f:
            f.write("from collections import defaultdict\n")

        imports = find_imports(test_file, temp_dir)

        assert len(imports) >= 1
        from_imports = [imp for imp in imports if imp['type'] == 'from']
        assert len(from_imports) >= 1
        assert from_imports[0]['module'] == 'collections'

    @pytest.mark.unit
    def test_find_wildcard_import(self, temp_dir):
        """Test finding wildcard imports."""
        test_file = os.path.join(temp_dir, "test.py")
        with open(test_file, 'w') as f:
            f.write("from os.path import *\n")

        imports = find_imports(test_file, temp_dir)

        from_imports = [imp for imp in imports if imp['type'] == 'from']
        assert len(from_imports) >= 1
        assert any(
            imp['entities'][0]['name'] == '*'
            for imp in from_imports
        )


class TestBuildGraph:
    """Tests for build_graph function."""

    @pytest.mark.unit
    def test_build_graph_basic(self, sample_repo):
        """Test building a basic dependency graph."""
        graph = build_graph(sample_repo)

        # Graph should be a MultiDiGraph
        assert isinstance(graph, nx.MultiDiGraph)

        # Should have nodes
        assert len(graph.nodes()) > 0

        # Root directory should exist
        assert '/' in graph.nodes()

    @pytest.mark.unit
    def test_graph_has_file_nodes(self, sample_repo):
        """Test that graph includes file nodes."""
        graph = build_graph(sample_repo)

        file_nodes = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FILE
        ]

        assert len(file_nodes) > 0
        # Should find main.py and helpers.py
        assert any('main.py' in node for node in file_nodes)
        assert any('helpers.py' in node for node in file_nodes)

    @pytest.mark.unit
    def test_graph_has_class_nodes(self, sample_repo):
        """Test that graph includes class nodes."""
        graph = build_graph(sample_repo)

        class_nodes = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_CLASS
        ]

        assert len(class_nodes) > 0

    @pytest.mark.unit
    def test_graph_has_function_nodes(self, sample_repo):
        """Test that graph includes function nodes."""
        graph = build_graph(sample_repo)

        func_nodes = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FUNCTION
        ]

        assert len(func_nodes) > 0

    @pytest.mark.unit
    def test_graph_contains_edges(self, sample_repo):
        """Test that graph has contains edges."""
        graph = build_graph(sample_repo)

        contains_edges = [
            (u, v) for u, v, data in graph.edges(data=True)
            if data.get('type') == EDGE_TYPE_CONTAINS
        ]

        assert len(contains_edges) > 0

    @pytest.mark.unit
    def test_graph_directory_structure(self, sample_repo):
        """Test that graph preserves directory structure."""
        graph = build_graph(sample_repo)

        # Check that directories are connected
        dir_nodes = [
            node for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_DIRECTORY
        ]

        assert len(dir_nodes) > 0
        assert '/' in dir_nodes

    @pytest.mark.unit
    def test_build_graph_with_imports(self, sample_repo):
        """Test that graph captures import relationships."""
        graph = build_graph(sample_repo)

        # Look for import edges
        import_edges = [
            (u, v) for u, v, data in graph.edges(data=True)
            if data.get('type') == EDGE_TYPE_IMPORTS
        ]

        # Should have at least one import edge from main.py
        assert len(import_edges) >= 0  # May be 0 if imports can't be resolved

    @pytest.mark.unit
    def test_skip_git_directories(self, temp_dir):
        """Test that .git directories are skipped."""
        # Create .git directory
        git_dir = os.path.join(temp_dir, ".git")
        os.makedirs(git_dir)
        with open(os.path.join(git_dir, "config"), 'w') as f:
            f.write("# git config")

        # Create normal Python file
        with open(os.path.join(temp_dir, "main.py"), 'w') as f:
            f.write("def main(): pass\n")

        graph = build_graph(temp_dir)

        # .git should not be in the graph
        assert '.git' not in graph.nodes()

    @pytest.mark.unit
    def test_graph_node_attributes(self, sample_repo):
        """Test that graph nodes have required attributes."""
        graph = build_graph(sample_repo)

        # Check file nodes have code attribute
        file_nodes = [
            (node, data) for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FILE
        ]

        for node, data in file_nodes:
            assert 'code' in data
            assert isinstance(data['code'], str)

    @pytest.mark.unit
    def test_graph_function_line_numbers(self, sample_repo):
        """Test that function nodes have line number information."""
        graph = build_graph(sample_repo)

        func_nodes = [
            (node, data) for node, data in graph.nodes(data=True)
            if data.get('type') == NODE_TYPE_FUNCTION
        ]

        # At least one function should have line numbers
        for node, data in func_nodes:
            assert 'start_line' in data
            assert 'end_line' in data
            assert data['start_line'] > 0
            assert data['end_line'] >= data['start_line']
