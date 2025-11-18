"""Data source management for report generation."""
import pandas as pd
import streamlit as st
from pathlib import Path
from typing import List, Optional, Any
import json
from shared.config import Config
from shared.data_utils import read_data_source
from loguru import logger


class DataSourceManager:
    """Manage data sources for reports."""

    def __init__(self):
        self.sources_dir = Config.REPORT_STORAGE_PATH / 'data_sources'
        self.sources_dir.mkdir(parents=True, exist_ok=True)
        self.config_file = self.sources_dir / 'sources.json'

        # Initialize session state
        if 'data_sources' not in st.session_state:
            st.session_state['data_sources'] = self._load_config()

    def _load_config(self) -> dict:
        """Load data sources configuration."""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return {}

    def _save_config(self):
        """Save data sources configuration."""
        with open(self.config_file, 'w') as f:
            json.dump(st.session_state['data_sources'], f, indent=2)

    def list_sources(self) -> List[str]:
        """List all configured data sources."""
        return list(st.session_state['data_sources'].keys())

    def add_csv_source(self, name: str, file) -> bool:
        """Add a CSV data source."""
        try:
            # Save file
            file_path = self.sources_dir / f"{name}.csv"
            df = pd.read_csv(file)
            df.to_csv(file_path, index=False)

            # Update config
            st.session_state['data_sources'][name] = {
                'type': 'csv',
                'path': str(file_path),
                'rows': len(df),
                'columns': len(df.columns)
            }
            self._save_config()

            logger.info(f"Added CSV source: {name}")
            return True
        except Exception as e:
            logger.error(f"Error adding CSV source: {str(e)}")
            return False

    def add_excel_source(self, name: str, file, sheet_name: Optional[str] = None) -> bool:
        """Add an Excel data source."""
        try:
            # Save file
            file_path = self.sources_dir / f"{name}.xlsx"

            with open(file_path, 'wb') as f:
                f.write(file.getbuffer())

            # Load to verify
            df = pd.read_excel(file_path, sheet_name=sheet_name or 0)

            # Update config
            st.session_state['data_sources'][name] = {
                'type': 'excel',
                'path': str(file_path),
                'sheet_name': sheet_name,
                'rows': len(df),
                'columns': len(df.columns)
            }
            self._save_config()

            logger.info(f"Added Excel source: {name}")
            return True
        except Exception as e:
            logger.error(f"Error adding Excel source: {str(e)}")
            return False

    def add_sample_source(self, name: str, sample_type: str) -> bool:
        """Add a sample data source for demo purposes."""
        try:
            if sample_type == "Sales Data":
                df = pd.DataFrame({
                    'Date': pd.date_range(start='2024-01-01', periods=30, freq='D'),
                    'Product': ['Product A', 'Product B', 'Product C'] * 10,
                    'Sales': [100 + i * 5 for i in range(30)],
                    'Revenue': [1000 + i * 50 for i in range(30)],
                    'Region': ['North', 'South', 'East', 'West'] * 7 + ['North', 'South']
                })
            elif sample_type == "Customer Data":
                df = pd.DataFrame({
                    'Customer ID': range(1, 51),
                    'Name': [f'Customer {i}' for i in range(1, 51)],
                    'Email': [f'customer{i}@example.com' for i in range(1, 51)],
                    'Signup Date': pd.date_range(start='2023-01-01', periods=50, freq='W'),
                    'Total Purchases': [i * 2 for i in range(1, 51)],
                    'Lifetime Value': [i * 100 for i in range(1, 51)]
                })
            elif sample_type == "Product Data":
                df = pd.DataFrame({
                    'Product ID': range(1, 21),
                    'Product Name': [f'Product {chr(65+i)}' for i in range(20)],
                    'Category': ['Electronics', 'Clothing', 'Food', 'Toys'] * 5,
                    'Price': [19.99 + i * 10 for i in range(20)],
                    'Stock': [100 - i * 3 for i in range(20)],
                    'Rating': [4.0 + (i % 10) * 0.1 for i in range(20)]
                })
            else:
                return False

            # Save file
            file_path = self.sources_dir / f"{name}.csv"
            df.to_csv(file_path, index=False)

            # Update config
            st.session_state['data_sources'][name] = {
                'type': 'sample',
                'sample_type': sample_type,
                'path': str(file_path),
                'rows': len(df),
                'columns': len(df.columns)
            }
            self._save_config()

            logger.info(f"Added sample source: {name}")
            return True
        except Exception as e:
            logger.error(f"Error adding sample source: {str(e)}")
            return False

    def load_source(self, name: str) -> pd.DataFrame:
        """Load data from a source."""
        if name not in st.session_state['data_sources']:
            raise ValueError(f"Data source not found: {name}")

        source_config = st.session_state['data_sources'][name]
        file_path = Path(source_config['path'])

        if not file_path.exists():
            raise FileNotFoundError(f"Data source file not found: {file_path}")

        if source_config['type'] in ['csv', 'sample']:
            return pd.read_csv(file_path)
        elif source_config['type'] == 'excel':
            sheet_name = source_config.get('sheet_name', 0)
            return pd.read_excel(file_path, sheet_name=sheet_name)
        else:
            raise ValueError(f"Unsupported source type: {source_config['type']}")

    def delete_source(self, name: str) -> bool:
        """Delete a data source."""
        try:
            if name in st.session_state['data_sources']:
                # Delete file
                source_config = st.session_state['data_sources'][name]
                file_path = Path(source_config['path'])
                if file_path.exists():
                    file_path.unlink()

                # Remove from config
                del st.session_state['data_sources'][name]
                self._save_config()

                logger.info(f"Deleted source: {name}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting source: {str(e)}")
            return False

    def get_source_info(self, name: str) -> dict:
        """Get information about a data source."""
        if name not in st.session_state['data_sources']:
            return {}

        return st.session_state['data_sources'][name]
