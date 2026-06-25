#!/usr/bin/env python3
"""
Test suite for CSV Header Comparison Tool
Tests various scenarios for header comparison logic.
"""

import unittest
import sys
import os
import logging
import functools
from typing import Callable, Any

# Add parent directory to path so we can import compare_headers
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from compare_headers import (
    read_csv_headers,
    find_only_in_first,
    find_common,
    check_order_preserved
)

# Configure logging for tests
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_compare_headers.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def log_test_execution(func: Callable) -> Callable:
    """
    Decorator to log test execution with results.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        test_name = func.__name__
        logger.info(f"Starting test: {test_name}")
        
        try:
            result = func(*args, **kwargs)
            logger.info(f"Test {test_name} passed")
            return result
        except Exception as e:
            logger.error(f"Test {test_name} failed: {str(e)}", exc_info=True)
            raise
    
    return wrapper


class TestCSVHeaderComparison(unittest.TestCase):
    """Test cases for CSV header comparison functions."""
    
    def setUp(self):
        """Set up test data directory path."""
        self.test_data_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), 
            "test_data"
        )
        logger.debug(f"Test data directory: {self.test_data_dir}")
    
    @log_test_execution
    def test_identical_headers(self):
        """Test 1: Two files with identical headers."""
        file1 = os.path.join(self.test_data_dir, "identical_1.csv")
        file2 = os.path.join(self.test_data_dir, "identical_2.csv")
        
        headers1 = read_csv_headers(file1)
        headers2 = read_csv_headers(file2)
        
        # Headers should be identical
        self.assertEqual(headers1, headers2)
        
        # No differences
        only_in_first = find_only_in_first(headers1, headers2)
        only_in_second = find_only_in_first(headers2, headers1)
        self.assertEqual(only_in_first, [])
        self.assertEqual(only_in_second, [])
        
        # All headers are common
        common = find_common(headers1, headers2)
        self.assertEqual(common, headers1)
        
        # Order is preserved
        same_order = check_order_preserved(headers1, headers2, common)
        self.assertTrue(same_order)
        
        print("✓ Test 1 passed: Identical headers")
    
    @log_test_execution
    def test_missing_header(self):
        """Test 2: Files where one header is missing."""
        file1 = os.path.join(self.test_data_dir, "missing_header_1.csv")
        file2 = os.path.join(self.test_data_dir, "missing_header_2.csv")
        
        headers1 = read_csv_headers(file1)
        headers2 = read_csv_headers(file2)
        
        # File 1 should have more headers
        self.assertGreater(len(headers1), len(headers2))
        
        # Find differences
        only_in_first = find_only_in_first(headers1, headers2)
        only_in_second = find_only_in_first(headers2, headers1)
        
        # File 1 has an extra header (created_at)
        self.assertIn("created_at", only_in_first)
        self.assertEqual(only_in_second, [])
        
        # Common headers should match file2
        common = find_common(headers1, headers2)
        self.assertEqual(common, headers2)
        
        print("✓ Test 2 passed: Missing header detected")
    
    @log_test_execution
    def test_extra_spaces(self):
        """Test 3: Files where headers have extra spaces."""
        file1 = os.path.join(self.test_data_dir, "extra_spaces_1.csv")
        file2 = os.path.join(self.test_data_dir, "extra_spaces_2.csv")
        
        headers1 = read_csv_headers(file1)
        headers2 = read_csv_headers(file2)
        
        # Headers should be identical after trimming
        self.assertEqual(headers1, headers2)
        
        # Verify that spaces were trimmed (customer_id should not have spaces)
        self.assertIn("customer_id", headers1)
        self.assertNotIn(" customer_id ", headers1)
        
        # All headers are common
        common = find_common(headers1, headers2)
        self.assertEqual(common, headers1)
        
        print("✓ Test 3 passed: Extra spaces trimmed correctly")
    
    @log_test_execution
    def test_different_order(self):
        """Test 4: Files with same headers but in different order."""
        file1 = os.path.join(self.test_data_dir, "different_order_1.csv")
        file2 = os.path.join(self.test_data_dir, "different_order_2.csv")
        
        headers1 = read_csv_headers(file1)
        headers2 = read_csv_headers(file2)
        
        # Same set of headers but different order
        self.assertNotEqual(headers1, headers2)
        self.assertEqual(set(headers1), set(headers2))
        
        # Find differences
        only_in_first = find_only_in_first(headers1, headers2)
        only_in_second = find_only_in_first(headers2, headers1)
        self.assertEqual(only_in_first, [])
        self.assertEqual(only_in_second, [])
        
        # All headers are common but in different order
        common = find_common(headers1, headers2)
        self.assertEqual(set(common), set(headers1))
        
        # Order should NOT be preserved
        same_order = check_order_preserved(headers1, headers2, common)
        self.assertFalse(same_order)
        
        print("✓ Test 4 passed: Different order detected")
    
    @log_test_execution
    def test_read_csv_headers_basic(self):
        """Test: Basic CSV header reading functionality."""
        file1 = os.path.join(self.test_data_dir, "identical_1.csv")
        headers = read_csv_headers(file1)
        
        # Should read exactly 5 headers
        self.assertEqual(len(headers), 5)
        
        # Headers should be strings
        for header in headers:
            self.assertIsInstance(header, str)
        
        # Expected headers in order
        expected = ["order_id", "customer_id", "amount", "currency", "status"]
        self.assertEqual(headers, expected)
        
        print("✓ Test 5 passed: Basic header reading")
    
    @log_test_execution
    def test_empty_common_headers(self):
        """Test: Order preservation with empty common headers."""
        # Order preservation should return True when no common headers
        result = check_order_preserved(["a", "b"], ["c", "d"], [])
        self.assertTrue(result)
        
        print("✓ Test 6 passed: Empty common headers")
    
    @log_test_execution
    def test_file_not_found(self):
        """Test: Error handling for missing file."""
        nonexistent_file = os.path.join(self.test_data_dir, "nonexistent_file.csv")
        
        with self.assertRaises(SystemExit) as context:
            read_csv_headers(nonexistent_file)
        
        self.assertEqual(context.exception.code, 1)
        print("✓ Test 7 passed: File not found error handling")
    
    @log_test_execution
    def test_empty_file(self):
        """Test: Error handling for empty file."""
        empty_file = os.path.join(self.test_data_dir, "empty_file.csv")
        
        with self.assertRaises(SystemExit) as context:
            read_csv_headers(empty_file)
        
        self.assertEqual(context.exception.code, 1)
        print("✓ Test 8 passed: Empty file error handling")
    
    @log_test_execution
    def test_empty_headers(self):
        """Test: Error handling for file with only whitespace headers."""
        empty_headers_file = os.path.join(self.test_data_dir, "empty_headers.csv")
        
        with self.assertRaises(SystemExit) as context:
            read_csv_headers(empty_headers_file)
        
        self.assertEqual(context.exception.code, 1)
        print("✓ Test 9 passed: Empty headers error handling")


def run_tests():
    """Run all tests."""
    logger.info("Starting test suite execution")
    
    # Create test suite
    suite = unittest.TestLoader().loadTestsFromTestCase(TestCSVHeaderComparison)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    logger.info(f"Running {suite.countTestCases()} tests")
    result = runner.run(suite)
    
    # Log results
    if result.wasSuccessful():
        logger.info(f"All {result.testsRun} tests passed successfully")
    else:
        logger.error(f"Test suite failed: {len(result.failures)} failures, {len(result.errors)} errors")
    
    # Return exit code
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    exit_code = run_tests()
    sys.exit(exit_code)
