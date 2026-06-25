#!/usr/bin/env python3
"""
CSV Header Comparison Tool
Compares headers of two CSV files and reports differences and ordering.
"""

import sys
import os
import logging
import functools
from typing import List, Callable, Any

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('compare_headers.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def log_execution(func: Callable) -> Callable:
    """
    Decorator to log function execution with arguments and results.
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        func_name = func.__name__
        logger.info(f"Executing function: {func_name}")
        logger.debug(f"Arguments: args={args}, kwargs={kwargs}")
        
        try:
            result = func(*args, **kwargs)
            logger.debug(f"Function {func_name} returned: {result}")
            logger.info(f"Function {func_name} completed successfully")
            return result
        except Exception as e:
            logger.error(f"Error in function {func_name}: {str(e)}", exc_info=True)
            raise
    
    return wrapper



@log_execution
def read_csv_headers(filepath):
    """
    Read and parse the first row of a CSV file as headers.
    Returns a list of trimmed header names.
    Raises ValueError if file is invalid or has no headers.
    """
    try:
        # Check if file exists
        if not os.path.exists(filepath):
            error_msg = f"File not found: '{filepath}' does not exist"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
        
        # Check if file is readable
        if not os.path.isfile(filepath):
            error_msg = f"Path is not a file: '{filepath}' is a directory or special file"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        # Check file size
        file_size = os.path.getsize(filepath)
        if file_size == 0:
            error_msg = f"Empty file: '{filepath}' has no content"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            first_line = f.readline().strip()
            
            # Check if first line is empty
            if not first_line:
                error_msg = f"Empty header row: '{filepath}' has no header content"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            # Split by comma and trim whitespace from each header
            headers = [header.strip() for header in first_line.split(',')]
            
            # Check if headers list is valid (no empty strings after split)
            if not headers:
                error_msg = f"Invalid header row: '{filepath}' could not parse headers"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            # Check for headers that are all empty after trimming
            valid_headers = [h for h in headers if h]
            if not valid_headers:
                error_msg = f"No valid headers: '{filepath}' has only whitespace/empty headers"
                logger.error(error_msg)
                raise ValueError(error_msg)
            
            logger.info(f"Successfully read {len(headers)} headers from {filepath}")
            logger.debug(f"Headers: {headers}")
            return headers
    
    except FileNotFoundError as e:
        error_msg = f"Error: File not found - {str(e)}"
        logger.error(error_msg)
        print(error_msg)
        sys.exit(1)
    except ValueError as e:
        error_msg = f"Error: Invalid CSV file - {str(e)}"
        logger.error(error_msg)
        print(error_msg)
        sys.exit(1)
    except IOError as e:
        error_msg = f"Error: Cannot read file - {str(e)}"
        logger.error(error_msg)
        print(error_msg)
        sys.exit(1)
    except Exception as e:
        error_msg = f"Error: Unexpected error reading file - {str(e)}"
        logger.error(error_msg, exc_info=True)
        print(error_msg)
        sys.exit(1)


@log_execution
def find_only_in_first(list1, list2):
    """Find elements only in list1"""
    result = [item for item in list1 if item not in list2]
    logger.debug(f"Found {len(result)} elements only in first list")
    return result


@log_execution
def find_common(list1, list2):
    """Find common elements between two lists"""
    result = [item for item in list1 if item in list2]
    logger.debug(f"Found {len(result)} common elements")
    return result


@log_execution
def check_order_preserved(list1, list2, common_headers):
    """
    Check if common headers appear in the same relative order in both lists.
    Returns True if the order is preserved, False otherwise.
    """
    if not common_headers:
        logger.debug("No common headers to check order")
        return True
    
    # Extract indices of common headers in both lists
    indices1 = [list1.index(header) for header in common_headers]
    indices2 = [list2.index(header) for header in common_headers]
    
    # Check if the relative order is the same
    order_preserved = indices1 == indices2
    logger.debug(f"Order preserved: {order_preserved}")
    return order_preserved


@log_execution
def compare_csv_headers(expected_file, actual_file):
    """
    Compare headers of two CSV files and print the results.
    """
    logger.info(f"Starting header comparison: {expected_file} vs {actual_file}")
    
    # Read headers from both files
    expected_headers = read_csv_headers(expected_file)
    actual_headers = read_csv_headers(actual_file)
    
    # Find differences
    only_in_expected = find_only_in_first(expected_headers, actual_headers)
    only_in_actual = find_only_in_first(actual_headers, expected_headers)
    common_headers = find_common(expected_headers, actual_headers)
    
    # Check if common headers are in the same relative order
    same_order = check_order_preserved(expected_headers, actual_headers, common_headers)
    
    # Get just the filenames for display
    expected_name = os.path.basename(expected_file)
    actual_name = os.path.basename(actual_file)
    
    logger.info(f"Comparison results:")
    logger.info(f"  Only in {expected_name}: {only_in_expected}")
    logger.info(f"  Only in {actual_name}: {only_in_actual}")
    logger.info(f"  Common headers: {common_headers}")
    logger.info(f"  Same order: {same_order}")
    
    # Print results
    print(f"Only in {expected_name}:")
    if only_in_expected:
        for header in only_in_expected:
            print(header)
    
    print(f"Only in {actual_name}:")
    if only_in_actual:
        for header in only_in_actual:
            print(header)
    
    print("Common headers:")
    if common_headers:
        for header in common_headers:
            print(header)
    
    print("Common headers in same relative order:")
    print(str(same_order).lower())


def main():
    """Main entry point"""
    logger.info("Starting CSV Header Comparison Tool")
    
    if len(sys.argv) < 3:
        error_msg = "Missing required arguments"
        logger.error(error_msg)
        print("\nUsage: python compare_headers.py <expected_file> <actual_file>")
        print("\nArguments:")
        print("  expected_file  Path to the expected CSV file (reference)")
        print("  actual_file    Path to the actual CSV file (to compare)")
        print("\nExample:")
        print("  python compare_headers.py expected_orders.csv actual_orders.csv")
        print("\nError: You must provide exactly 2 file paths\n")
        sys.exit(1)
    
    if len(sys.argv) > 3:
        error_msg = "Too many arguments provided"
        logger.error(error_msg)
        print("\nError: Too many arguments provided")
        print(f"Expected 2 arguments, got {len(sys.argv) - 1}")
        print("\nUsage: python compare_headers.py <expected_file> <actual_file>\n")
        sys.exit(1)
    
    expected_file = sys.argv[1]
    actual_file = sys.argv[2]
    
    logger.info(f"Arguments received - Expected: {expected_file}, Actual: {actual_file}")
    
    # Validate that both files are different
    if expected_file == actual_file:
        error_msg = "Cannot compare a file with itself"
        logger.error(error_msg)
        print(f"Error: {error_msg}")
        print(f"Expected file: {expected_file}")
        print(f"Actual file:   {actual_file}\n")
        sys.exit(1)
    
    compare_csv_headers(expected_file, actual_file)
    
    logger.info("CSV Header Comparison Tool completed successfully")


if __name__ == "__main__":
    main()
