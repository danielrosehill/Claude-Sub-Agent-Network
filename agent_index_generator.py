#!/usr/bin/env python3
"""
Agent Index Generator

Generates an alphabetical index of all agents in the repository based on the prompts-only folder.
Sorts by agent name, then description, with normalized category names from parent folders.
"""

import os
import re
from pathlib import Path
from typing import List, Dict, Tuple
import argparse


class AgentIndexGenerator:
    def __init__(self, base_path: str = None):
        """Initialize the generator with the base repository path."""
        if base_path is None:
            # Default to current script's directory
            self.base_path = Path(__file__).parent
        else:
            self.base_path = Path(base_path)
        
        self.prompts_only_path = self.base_path / "agents" / "prompts-only"
    
    def normalize_category_name(self, folder_name: str) -> str:
        """
        Normalize category name by replacing hyphens with spaces and capitalizing each word.
        
        Args:
            folder_name: The folder name to normalize
            
        Returns:
            Normalized category name with proper capitalization
        """
        # Replace hyphens with spaces
        normalized = folder_name.replace('-', ' ')
        # Capitalize each word
        normalized = ' '.join(word.capitalize() for word in normalized.split())
        return normalized
    
    def extract_agent_info(self, file_path: Path) -> Tuple[str, str]:
        """
        Extract agent name and description from a markdown file.
        
        Args:
            file_path: Path to the agent markdown file
            
        Returns:
            Tuple of (agent_name, description)
        """
        # Agent name is the filename without extension
        agent_name = file_path.stem
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            # Extract first meaningful sentence as description
            # Remove any frontmatter if present
            if content.startswith('---'):
                # Skip frontmatter
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    content = parts[2].strip()
            
            # Get first paragraph or sentence as description
            lines = [line.strip() for line in content.split('\n') if line.strip()]
            if lines:
                description = lines[0]
                # Clean up the description - remove "Your task is to" prefix if present
                description = re.sub(r'^Your task is to\s*', '', description, flags=re.IGNORECASE)
                # Limit description length
                if len(description) > 150:
                    description = description[:147] + "..."
                return agent_name, description
            
        except Exception as e:
            print(f"Warning: Could not read {file_path}: {e}")
        
        return agent_name, "No description available"
    
    def collect_agents(self) -> List[Dict[str, str]]:
        """
        Collect all agent information from the prompts-only directory.
        
        Returns:
            List of dictionaries containing agent information
        """
        agents = []
        
        if not self.prompts_only_path.exists():
            print(f"Error: {self.prompts_only_path} does not exist")
            return agents
        
        # Walk through all subdirectories
        for category_dir in self.prompts_only_path.iterdir():
            if not category_dir.is_dir():
                continue
            
            category_name = self.normalize_category_name(category_dir.name)
            
            # Look for markdown files in this category
            for file_path in category_dir.rglob("*.md"):
                agent_name, description = self.extract_agent_info(file_path)
                
                agents.append({
                    'name': agent_name,
                    'description': description,
                    'category': category_name,
                    'file_path': str(file_path.relative_to(self.base_path))
                })
        
        return agents
    
    def sort_agents(self, agents: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """
        Sort agents alphabetically by name, then by description.
        
        Args:
            agents: List of agent dictionaries
            
        Returns:
            Sorted list of agent dictionaries
        """
        return sorted(agents, key=lambda x: (x['name'].lower(), x['description'].lower()))
    
    def generate_index(self, output_format: str = 'markdown') -> str:
        """
        Generate the agent index in the specified format.
        
        Args:
            output_format: Format for the output ('markdown', 'text', 'table', or 'json')
            
        Returns:
            Formatted index string
        """
        agents = self.collect_agents()
        sorted_agents = self.sort_agents(agents)
        
        if output_format == 'json':
            import json
            return json.dumps(sorted_agents, indent=2)
        
        elif output_format == 'table':
            lines = ["# Agent Index", ""]
            lines.append("This index contains all agents from the repository, sorted alphabetically by name.")
            lines.append("")
            lines.append("| Agent Name | Category | Description | File Path |")
            lines.append("|------------|----------|-------------|-----------|")
            
            for agent in sorted_agents:
                # Escape pipe characters in content for table format
                name = agent['name'].replace('|', '\\|')
                category = agent['category'].replace('|', '\\|')
                description = agent['description'].replace('|', '\\|')
                file_path = agent['file_path'].replace('|', '\\|')
                
                lines.append(f"| {name} | {category} | {description} | `{file_path}` |")
            
            return "\n".join(lines)
        
        elif output_format == 'text':
            lines = ["Agent Index", "=" * 50, ""]
            for agent in sorted_agents:
                lines.append(f"Name: {agent['name']}")
                lines.append(f"Category: {agent['category']}")
                lines.append(f"Description: {agent['description']}")
                lines.append(f"File: {agent['file_path']}")
                lines.append("")
            return "\n".join(lines)
        
        else:  # markdown format (default)
            lines = ["# Agent Index", ""]
            lines.append("This index contains all agents from the repository, sorted alphabetically by name.")
            lines.append("")
            
            current_letter = ""
            for agent in sorted_agents:
                # Add letter section headers
                first_letter = agent['name'][0].upper()
                if first_letter != current_letter:
                    current_letter = first_letter
                    lines.append(f"## {current_letter}")
                    lines.append("")
                
                # Add agent entry
                lines.append(f"### {agent['name']}")
                lines.append(f"**Category:** {agent['category']}")
                lines.append(f"**Description:** {agent['description']}")
                lines.append(f"**File:** `{agent['file_path']}`")
                lines.append("")
            
            return "\n".join(lines)
    
    def save_index(self, output_file: str = None, output_format: str = 'markdown', track_growth: bool = True):
        """
        Generate and save the agent index to a file.
        
        Args:
            output_file: Output file path (defaults to AGENT_INDEX.md)
            output_format: Format for the output
            track_growth: Whether to record growth data point
        """
        if output_file is None:
            if output_format == 'json':
                output_file = self.base_path / "AGENT_INDEX.json"
            elif output_format == 'text':
                output_file = self.base_path / "AGENT_INDEX.txt"
            else:
                output_file = self.base_path / "AGENT_INDEX.md"
        else:
            output_file = Path(output_file)
        
        index_content = self.generate_index(output_format)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(index_content)
        
        agent_count = len(self.collect_agents())
        print(f"Agent index generated: {output_file}")
        print(f"Total agents indexed: {agent_count}")
        
        # Record growth data point if requested
        if track_growth:
            try:
                from growth_tracker import GrowthTracker
                tracker = GrowthTracker(str(self.base_path))
                growth_point = tracker.record_growth_point()
                print(f"Growth data recorded: {growth_point['total_agents']} agents at {growth_point['timestamp']}")
            except ImportError:
                print("Warning: Could not import growth_tracker module")
            except Exception as e:
                print(f"Warning: Could not record growth data: {e}")


def main():
    """Main function to run the agent index generator."""
    parser = argparse.ArgumentParser(description='Generate an alphabetical index of agents')
    parser.add_argument('--base-path', '-b', help='Base path to the repository')
    parser.add_argument('--output', '-o', help='Output file path')
    parser.add_argument('--format', '-f', choices=['markdown', 'text', 'table', 'json'], 
                       default='markdown', help='Output format')
    parser.add_argument('--print', '-p', action='store_true', 
                       help='Print to stdout instead of saving to file')
    parser.add_argument('--no-growth-tracking', action='store_true',
                       help='Disable automatic growth tracking')
    
    args = parser.parse_args()
    
    generator = AgentIndexGenerator(args.base_path)
    
    if args.print:
        print(generator.generate_index(args.format))
    else:
        track_growth = not args.no_growth_tracking
        generator.save_index(args.output, args.format, track_growth)


if __name__ == "__main__":
    main()
