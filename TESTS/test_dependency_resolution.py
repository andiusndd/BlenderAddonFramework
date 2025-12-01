"""
Property-based tests for Dependency Resolution.

**Feature: framework-improvements, Property 1: Topological Sort Correctness**
**Feature: framework-improvements, Property 2: Cycle Detection Completeness**
**Feature: framework-improvements, Property 3: Missing Dependency Handling**
"""

import sys
import os
from pathlib import Path
from unittest.mock import MagicMock

# Setup path and mock bpy BEFORE any framework imports
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

if 'bpy' not in sys.modules:
    bpy_mock = MagicMock()
    bpy_mock.utils.user_resource.return_value = "/tmp/blender_test"
    sys.modules['bpy'] = bpy_mock

import pytest
from hypothesis import given, strategies as st, settings, assume
from typing import Type

from FEATURE.auto_discovery import FeatureDiscovery
from FEATURE.feature_base import FeatureBase


def create_mock_feature(feature_id: str, dependencies: list[str]) -> Type[FeatureBase]:
    """Create a mock feature class for testing."""
    class MockFeature(FeatureBase):
        FEATURE_ID = feature_id
        FEATURE_NAME = f"Mock {feature_id}"
        FEATURE_VERSION = "1.0.0"
        DEPENDENCIES = dependencies
    
    return MockFeature


# Strategy to generate valid feature IDs
feature_id_strategy = st.text(
    alphabet=st.characters(whitelist_categories=('Ll',), whitelist_characters='_'),
    min_size=1,
    max_size=10
).filter(lambda x: x and not x.startswith('_'))


# Strategy to generate a DAG (Directed Acyclic Graph) of features
@st.composite
def dag_features_strategy(draw):
    """Generate a list of features forming a valid DAG."""
    num_features = draw(st.integers(min_value=1, max_value=10))
    feature_ids = [f"feature_{i}" for i in range(num_features)]
    
    features = []
    for i, fid in enumerate(feature_ids):
        # Can only depend on features that come before (ensures DAG)
        possible_deps = feature_ids[:i]
        if possible_deps:
            num_deps = draw(st.integers(min_value=0, max_value=min(3, len(possible_deps))))
            deps = draw(st.lists(
                st.sampled_from(possible_deps),
                min_size=num_deps,
                max_size=num_deps,
                unique=True
            ))
        else:
            deps = []
        
        features.append(create_mock_feature(fid, deps))
    
    return features


# Strategy to generate features with cycles
@st.composite
def cyclic_features_strategy(draw):
    """Generate a list of features containing at least one cycle."""
    num_features = draw(st.integers(min_value=2, max_value=5))
    feature_ids = [f"feature_{i}" for i in range(num_features)]
    
    features = []
    
    # Create a cycle: feature_0 -> feature_1 -> ... -> feature_0
    for i, fid in enumerate(feature_ids):
        next_idx = (i + 1) % num_features
        deps = [feature_ids[next_idx]]
        features.append(create_mock_feature(fid, deps))
    
    return features


# Strategy to generate features with missing dependencies
@st.composite
def missing_deps_features_strategy(draw):
    """Generate features where some have missing dependencies."""
    num_features = draw(st.integers(min_value=1, max_value=5))
    feature_ids = [f"feature_{i}" for i in range(num_features)]
    
    features = []
    for i, fid in enumerate(feature_ids):
        # Some features have dependencies on non-existent features
        if draw(st.booleans()):
            deps = [f"nonexistent_{i}"]
        else:
            deps = []
        features.append(create_mock_feature(fid, deps))
    
    # Ensure at least one has missing dependency
    if not any(f.DEPENDENCIES and f.DEPENDENCIES[0].startswith("nonexistent") for f in features):
        features.append(create_mock_feature("feature_missing", ["nonexistent_dep"]))
    
    return features


class TestTopologicalSort:
    """
    **Feature: framework-improvements, Property 1: Topological Sort Correctness**
    **Validates: Requirements 1.1, 1.4**
    """
    
    @given(dag_features_strategy())
    @settings(max_examples=100)
    def test_dependencies_come_before_dependents(self, features: list[Type[FeatureBase]]):
        """
        Property 1: For any valid DAG, after sorting, every feature appears
        after all of its dependencies.
        """
        sorted_features = FeatureDiscovery._resolve_dependencies(features)
        
        # Build position map
        position = {f.FEATURE_ID: i for i, f in enumerate(sorted_features)}
        
        # Verify: each feature comes after its dependencies
        for feature in sorted_features:
            for dep in (feature.DEPENDENCIES or []):
                if dep in position:
                    assert position[dep] < position[feature.FEATURE_ID], \
                        f"Dependency {dep} should come before {feature.FEATURE_ID}"
    
    @given(dag_features_strategy())
    @settings(max_examples=100)
    def test_all_features_included(self, features: list[Type[FeatureBase]]):
        """All features from a valid DAG should be in the sorted result."""
        sorted_features = FeatureDiscovery._resolve_dependencies(features)
        
        input_ids = {f.FEATURE_ID for f in features if f.FEATURE_ID}
        output_ids = {f.FEATURE_ID for f in sorted_features}
        
        assert input_ids == output_ids, "All features should be in sorted result"


class TestCycleDetection:
    """
    **Feature: framework-improvements, Property 2: Cycle Detection Completeness**
    **Validates: Requirements 1.2**
    """
    
    @given(cyclic_features_strategy())
    @settings(max_examples=100)
    def test_cycles_are_detected(self, features: list[Type[FeatureBase]]):
        """
        Property 2: For any graph with cycles, at least one cycle is detected.
        """
        cycles = FeatureDiscovery._detect_cycles(features)
        
        assert len(cycles) > 0, "Cycles should be detected in cyclic graph"
    
    @given(dag_features_strategy())
    @settings(max_examples=100)
    def test_no_false_positives(self, features: list[Type[FeatureBase]]):
        """DAGs should not have any cycles detected."""
        cycles = FeatureDiscovery._detect_cycles(features)
        
        assert len(cycles) == 0, "DAG should have no cycles"


class TestMissingDependencies:
    """
    **Feature: framework-improvements, Property 3: Missing Dependency Handling**
    **Validates: Requirements 1.3**
    """
    
    @given(missing_deps_features_strategy())
    @settings(max_examples=100)
    def test_features_with_missing_deps_excluded(self, features: list[Type[FeatureBase]]):
        """
        Property 3: Features with missing dependencies are excluded from result.
        """
        sorted_features = FeatureDiscovery._resolve_dependencies(features)
        
        # Get all available feature IDs
        available_ids = {f.FEATURE_ID for f in features if f.FEATURE_ID}
        
        # Verify no feature in result has missing dependencies
        for feature in sorted_features:
            for dep in (feature.DEPENDENCIES or []):
                assert dep in available_ids, \
                    f"Feature {feature.FEATURE_ID} has missing dependency {dep}"
