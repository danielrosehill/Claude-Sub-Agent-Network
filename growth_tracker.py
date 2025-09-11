#!/usr/bin/env python3
"""
Growth Tracker for Claude Sub Agent Network

Tracks the growth of the agent collection over time by recording agent counts
with timestamps in a JSON file for future charting and analysis.
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional
from agent_index_generator import AgentIndexGenerator


class GrowthTracker:
    def __init__(self, base_path: str = None):
        """Initialize the growth tracker with the base repository path."""
        if base_path is None:
            # Default to current script's directory
            self.base_path = Path(__file__).parent
        else:
            self.base_path = Path(base_path)
        
        self.growth_file = self.base_path / "growth_data.json"
        self.agent_generator = AgentIndexGenerator(base_path)
    
    def load_growth_data(self) -> List[Dict]:
        """
        Load existing growth data from JSON file.
        
        Returns:
            List of growth data entries, empty list if file doesn't exist
        """
        if not self.growth_file.exists():
            return []
        
        try:
            with open(self.growth_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Could not load growth data: {e}")
            return []
    
    def save_growth_data(self, data: List[Dict]):
        """
        Save growth data to JSON file.
        
        Args:
            data: List of growth data entries to save
        """
        try:
            with open(self.growth_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error: Could not save growth data: {e}")
    
    def get_current_agent_count(self) -> Dict[str, int]:
        """
        Get current agent count by category and total.
        
        Returns:
            Dictionary with agent counts by category and total
        """
        agents = self.agent_generator.collect_agents()
        
        # Count by category
        category_counts = {}
        for agent in agents:
            category = agent['category']
            category_counts[category] = category_counts.get(category, 0) + 1
        
        return {
            'total': len(agents),
            'by_category': category_counts
        }
    
    def record_growth_point(self, custom_timestamp: Optional[str] = None) -> Dict:
        """
        Record a new growth data point with current agent count and timestamp.
        
        Args:
            custom_timestamp: Optional custom timestamp (ISO format), uses current time if None
            
        Returns:
            The recorded growth data point
        """
        # Get current timestamp
        if custom_timestamp:
            timestamp = custom_timestamp
        else:
            timestamp = datetime.now(timezone.utc).isoformat()
        
        # Get current agent counts
        counts = self.get_current_agent_count()
        
        # Create growth data point
        growth_point = {
            'timestamp': timestamp,
            'total_agents': counts['total'],
            'agents_by_category': counts['by_category'],
            'recorded_at': datetime.now(timezone.utc).isoformat()
        }
        
        # Load existing data
        growth_data = self.load_growth_data()
        
        # Add new point
        growth_data.append(growth_point)
        
        # Save updated data
        self.save_growth_data(growth_data)
        
        return growth_point
    
    def get_growth_summary(self) -> Dict:
        """
        Get a summary of growth data including latest counts and trends.
        
        Returns:
            Dictionary with growth summary information
        """
        growth_data = self.load_growth_data()
        
        if not growth_data:
            return {
                'total_records': 0,
                'latest_count': 0,
                'first_recorded': None,
                'last_recorded': None,
                'growth_trend': None
            }
        
        # Sort by timestamp to ensure chronological order
        growth_data.sort(key=lambda x: x['timestamp'])
        
        first_record = growth_data[0]
        latest_record = growth_data[-1]
        
        # Calculate growth trend
        growth_trend = None
        if len(growth_data) >= 2:
            first_count = first_record['total_agents']
            latest_count = latest_record['total_agents']
            growth_trend = latest_count - first_count
        
        return {
            'total_records': len(growth_data),
            'latest_count': latest_record['total_agents'],
            'first_recorded': first_record['timestamp'],
            'last_recorded': latest_record['timestamp'],
            'growth_trend': growth_trend,
            'latest_categories': latest_record.get('agents_by_category', {})
        }
    
    def export_for_charting(self, output_file: Optional[str] = None) -> str:
        """
        Export growth data in a format optimized for charting libraries.
        
        Args:
            output_file: Optional output file path
            
        Returns:
            Path to the exported file
        """
        if output_file is None:
            output_file = self.base_path / "growth_chart_data.json"
        else:
            output_file = Path(output_file)
        
        growth_data = self.load_growth_data()
        
        # Transform data for charting
        chart_data = {
            'timestamps': [],
            'total_counts': [],
            'category_data': {},
            'metadata': {
                'generated_at': datetime.now(timezone.utc).isoformat(),
                'total_records': len(growth_data),
                'date_range': {
                    'start': growth_data[0]['timestamp'] if growth_data else None,
                    'end': growth_data[-1]['timestamp'] if growth_data else None
                }
            }
        }
        
        # Extract all unique categories
        all_categories = set()
        for record in growth_data:
            if 'agents_by_category' in record:
                all_categories.update(record['agents_by_category'].keys())
        
        # Initialize category data structure
        for category in all_categories:
            chart_data['category_data'][category] = []
        
        # Process each record
        for record in sorted(growth_data, key=lambda x: x['timestamp']):
            chart_data['timestamps'].append(record['timestamp'])
            chart_data['total_counts'].append(record['total_agents'])
            
            # Add category counts (0 if category not present in this record)
            category_counts = record.get('agents_by_category', {})
            for category in all_categories:
                chart_data['category_data'][category].append(
                    category_counts.get(category, 0)
                )
        
        # Save chart data
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(chart_data, f, indent=2, ensure_ascii=False)
        
        return str(output_file)


def main():
    """Main function for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Track agent collection growth over time')
    parser.add_argument('--base-path', '-b', help='Base path to the repository')
    parser.add_argument('--record', '-r', action='store_true', 
                       help='Record a new growth data point')
    parser.add_argument('--summary', '-s', action='store_true',
                       help='Show growth summary')
    parser.add_argument('--export', '-e', help='Export data for charting to specified file')
    parser.add_argument('--timestamp', '-t', help='Custom timestamp for recording (ISO format)')
    
    args = parser.parse_args()
    
    tracker = GrowthTracker(args.base_path)
    
    if args.record:
        point = tracker.record_growth_point(args.timestamp)
        print(f"Recorded growth point: {point['total_agents']} agents at {point['timestamp']}")
    
    if args.summary:
        summary = tracker.get_growth_summary()
        print("\nGrowth Summary:")
        print(f"Total records: {summary['total_records']}")
        print(f"Latest count: {summary['latest_count']} agents")
        if summary['growth_trend'] is not None:
            print(f"Growth trend: +{summary['growth_trend']} agents since first record")
        print(f"First recorded: {summary['first_recorded']}")
        print(f"Last recorded: {summary['last_recorded']}")
        
        if summary['latest_categories']:
            print("\nLatest counts by category:")
            for category, count in sorted(summary['latest_categories'].items()):
                print(f"  {category}: {count}")
    
    if args.export:
        output_file = tracker.export_for_charting(args.export)
        print(f"Chart data exported to: {output_file}")


if __name__ == "__main__":
    main()
