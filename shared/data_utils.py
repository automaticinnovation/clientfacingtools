"""Data utilities for processing and validation."""
import pandas as pd
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from datetime import datetime
import re


def validate_email(email: str) -> bool:
    """Validate email address format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to prevent security issues."""
    # Remove or replace dangerous characters
    filename = re.sub(r'[^\w\s.-]', '', filename)
    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')
    # Limit length
    if len(filename) > 200:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:200] + ('.' + ext if ext else '')
    return filename


def safe_json_loads(json_string: str, default: Any = None) -> Any:
    """Safely load JSON with a default fallback."""
    try:
        return json.loads(json_string)
    except (json.JSONDecodeError, TypeError):
        return default


def read_data_source(source_path: Union[str, Path], **kwargs) -> pd.DataFrame:
    """
    Read data from various file formats.

    Args:
        source_path: Path to data file
        **kwargs: Additional arguments for pandas read functions

    Returns:
        DataFrame containing the data
    """
    source_path = Path(source_path)
    extension = source_path.suffix.lower()

    readers = {
        '.csv': pd.read_csv,
        '.xlsx': pd.read_excel,
        '.xls': pd.read_excel,
        '.json': pd.read_json,
        '.parquet': pd.read_parquet,
        '.feather': pd.read_feather,
    }

    reader = readers.get(extension)
    if not reader:
        raise ValueError(f"Unsupported file format: {extension}")

    return reader(source_path, **kwargs)


def export_dataframe(
    df: pd.DataFrame,
    output_path: Union[str, Path],
    format: Optional[str] = None,
    **kwargs
) -> Path:
    """
    Export DataFrame to various formats.

    Args:
        df: DataFrame to export
        output_path: Path for output file
        format: Output format (csv, excel, json, parquet). If None, inferred from path
        **kwargs: Additional arguments for pandas export functions

    Returns:
        Path to the exported file
    """
    output_path = Path(output_path)

    if format is None:
        format = output_path.suffix.lower().lstrip('.')

    exporters = {
        'csv': lambda df, path: df.to_csv(path, index=False, **kwargs),
        'xlsx': lambda df, path: df.to_excel(path, index=False, engine='openpyxl', **kwargs),
        'excel': lambda df, path: df.to_excel(path, index=False, engine='openpyxl', **kwargs),
        'json': lambda df, path: df.to_json(path, orient='records', **kwargs),
        'parquet': lambda df, path: df.to_parquet(path, **kwargs),
    }

    exporter = exporters.get(format)
    if not exporter:
        raise ValueError(f"Unsupported export format: {format}")

    exporter(df, output_path)
    return output_path


def clean_dataframe(df: pd.DataFrame, options: Optional[Dict] = None) -> pd.DataFrame:
    """
    Clean and prepare DataFrame with common operations.

    Args:
        df: DataFrame to clean
        options: Dictionary of cleaning options

    Returns:
        Cleaned DataFrame
    """
    if options is None:
        options = {}

    df = df.copy()

    # Remove duplicates
    if options.get('remove_duplicates', True):
        df = df.drop_duplicates()

    # Handle missing values
    if options.get('drop_na', False):
        df = df.dropna()
    elif options.get('fill_na'):
        df = df.fillna(options['fill_na'])

    # Strip whitespace from string columns
    if options.get('strip_strings', True):
        string_columns = df.select_dtypes(include=['object']).columns
        df[string_columns] = df[string_columns].apply(lambda x: x.str.strip() if x.dtype == 'object' else x)

    # Convert dates
    if options.get('date_columns'):
        for col in options['date_columns']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')

    # Remove empty rows/columns
    if options.get('remove_empty', True):
        df = df.dropna(how='all', axis=0)  # Remove empty rows
        df = df.dropna(how='all', axis=1)  # Remove empty columns

    return df


def merge_data_sources(sources: List[pd.DataFrame], how: str = 'outer', on: Optional[Union[str, List[str]]] = None) -> pd.DataFrame:
    """
    Merge multiple data sources.

    Args:
        sources: List of DataFrames to merge
        how: How to merge ('inner', 'outer', 'left', 'right')
        on: Column(s) to merge on

    Returns:
        Merged DataFrame
    """
    if not sources:
        return pd.DataFrame()

    if len(sources) == 1:
        return sources[0]

    result = sources[0]
    for df in sources[1:]:
        if on:
            result = pd.merge(result, df, how=how, on=on)
        else:
            result = pd.merge(result, df, how=how, left_index=True, right_index=True, suffixes=('', '_dup'))

    return result


def generate_summary_stats(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generate summary statistics for a DataFrame.

    Args:
        df: DataFrame to summarize

    Returns:
        Dictionary containing summary statistics
    """
    summary = {
        'row_count': len(df),
        'column_count': len(df.columns),
        'columns': list(df.columns),
        'dtypes': df.dtypes.astype(str).to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'memory_usage_mb': df.memory_usage(deep=True).sum() / 1024 / 1024,
    }

    # Numeric column stats
    numeric_cols = df.select_dtypes(include=['number']).columns
    if len(numeric_cols) > 0:
        summary['numeric_stats'] = df[numeric_cols].describe().to_dict()

    # Categorical column stats
    categorical_cols = df.select_dtypes(include=['object']).columns
    if len(categorical_cols) > 0:
        summary['categorical_stats'] = {
            col: {
                'unique_count': df[col].nunique(),
                'top_values': df[col].value_counts().head(5).to_dict()
            }
            for col in categorical_cols
        }

    return summary


def create_data_dictionary(df: pd.DataFrame, descriptions: Optional[Dict[str, str]] = None) -> pd.DataFrame:
    """
    Create a data dictionary for a DataFrame.

    Args:
        df: DataFrame to document
        descriptions: Optional dictionary of column descriptions

    Returns:
        DataFrame containing data dictionary
    """
    dictionary = []

    for col in df.columns:
        info = {
            'Column Name': col,
            'Data Type': str(df[col].dtype),
            'Non-Null Count': df[col].notna().sum(),
            'Null Count': df[col].isna().sum(),
            'Unique Values': df[col].nunique(),
        }

        if descriptions and col in descriptions:
            info['Description'] = descriptions[col]

        # Sample values
        sample_values = df[col].dropna().unique()[:3]
        info['Sample Values'] = ', '.join([str(v) for v in sample_values])

        dictionary.append(info)

    return pd.DataFrame(dictionary)


def validate_data_schema(df: pd.DataFrame, schema: Dict[str, Any]) -> List[str]:
    """
    Validate DataFrame against a schema.

    Args:
        df: DataFrame to validate
        schema: Schema definition with column names and types

    Returns:
        List of validation errors (empty if valid)
    """
    errors = []

    # Check required columns
    if 'required_columns' in schema:
        missing_cols = set(schema['required_columns']) - set(df.columns)
        if missing_cols:
            errors.append(f"Missing required columns: {', '.join(missing_cols)}")

    # Check column types
    if 'column_types' in schema:
        for col, expected_type in schema['column_types'].items():
            if col in df.columns:
                if str(df[col].dtype) != expected_type:
                    errors.append(f"Column '{col}' has type '{df[col].dtype}' but expected '{expected_type}'")

    # Check value constraints
    if 'constraints' in schema:
        for col, constraint in schema['constraints'].items():
            if col not in df.columns:
                continue

            # Check for allowed values
            if 'allowed_values' in constraint:
                invalid = df[~df[col].isin(constraint['allowed_values'])][col].unique()
                if len(invalid) > 0:
                    errors.append(f"Column '{col}' has invalid values: {', '.join([str(v) for v in invalid[:5]])}")

            # Check min/max for numeric columns
            if 'min' in constraint:
                below_min = df[df[col] < constraint['min']][col].count()
                if below_min > 0:
                    errors.append(f"Column '{col}' has {below_min} values below minimum {constraint['min']}")

            if 'max' in constraint:
                above_max = df[df[col] > constraint['max']][col].count()
                if above_max > 0:
                    errors.append(f"Column '{col}' has {above_max} values above maximum {constraint['max']}")

    return errors


def format_bytes(bytes_size: int) -> str:
    """Format bytes into human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"


def format_duration(seconds: float) -> str:
    """Format duration in seconds to human-readable format."""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} hours"
