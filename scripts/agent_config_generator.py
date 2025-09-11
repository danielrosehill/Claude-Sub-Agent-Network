#!/usr/bin/env python3
"""
Claude Sub-Agent Configuration Generator

This script processes agents from the prompts-only folder and generates
Claude Code sub-agent configurations with proper frontmatter using Ollama.
"""

import os
import json
import requests
import shutil
from pathlib import Path
from typing import Dict, List, Optional
import re


class OllamaClient:
    """Client for interacting with Ollama API"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.2"):
        self.base_url = base_url
        self.model = model
    
    def generate_json(self, prompt: str, system_prompt: str = None) -> dict:
        """Generate JSON response using Ollama"""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": "json"
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            result = response.json()["response"].strip()
            return json.loads(result)
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return {}


class AgentConfigGenerator:
    """Generates Claude Code sub-agent configurations"""
    
    def __init__(self, repo_path: str, model: str = "llama3.2"):
        self.repo_path = Path(repo_path)
        self.prompts_only_dir = self.repo_path / "agents" / "prompts-only"
        self.with_frontmatter_dir = self.repo_path / "agents" / "with-frontmatter"
        self.ollama = OllamaClient(model=model)
        
        # Ensure output directory exists
        self.with_frontmatter_dir.mkdir(parents=True, exist_ok=True)
    
    def sanitize_name(self, filename: str) -> str:
        """Convert filename to valid sub-agent name format"""
        # Remove .md extension
        name = filename.replace('.md', '')
        # Convert to lowercase and replace spaces/underscores with hyphens
        name = re.sub(r'[_\s]+', '-', name.lower())
        # Remove any non-alphanumeric characters except hyphens
        name = re.sub(r'[^a-z0-9-]', '', name)
        # Remove multiple consecutive hyphens
        name = re.sub(r'-+', '-', name)
        # Remove leading/trailing hyphens
        name = name.strip('-')
        return name
    
    def generate_metadata(self, agent_content: str, original_filename: str) -> dict:
        """Generate name and description using Ollama with JSON output"""
        system_prompt = """You are an expert at analyzing AI agent prompts and creating metadata for Claude Code sub-agents.

You must respond with valid JSON containing exactly these fields:
- "name": A concise agent name (2-4 words, lowercase with hyphens, no generic terms)
- "description": A description starting with "Use this agent when..." (1-2 sentences max)

Examples:
{"name": "file-analyzer", "description": "Use this agent when you need to analyze and summarize file contents, particularly log files or other verbose outputs."}
{"name": "readme-writer", "description": "Use this agent when you want to create professional documentation for GitHub repositories with proper structure."}
{"name": "docker-containerizer", "description": "Use this agent when you need to containerize applications using Docker with optimized configurations."}"""
        
        prompt = f"""Original filename: {original_filename}

Agent Content:
{agent_content[:1000]}...

Generate JSON with name and description for this agent:"""
        
        result = self.ollama.generate_json(prompt, system_prompt)
        
        # Fallback if generation fails
        if not result or "name" not in result or "description" not in result:
            sanitized_name = self.sanitize_name(original_filename)
            result = {
                "name": sanitized_name,
                "description": f"Use this agent for {sanitized_name.replace('-', ' ')} related tasks."
            }
        
        # Clean up the name
        result["name"] = self.sanitize_name(result["name"])
        
        return result
    
    
    def process_agent_file(self, file_path: Path, relative_path: Path) -> bool:
        """Process a single agent file"""
        try:
            # Read the original agent content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            if not content:
                print(f"Skipping empty file: {file_path}")
                return False
            
            # Generate name and description using Ollama
            original_filename = file_path.stem
            metadata = self.generate_metadata(content, original_filename)
            agent_name = metadata["name"]
            description = metadata["description"]
            
            # Create the frontmatter
            frontmatter = f"""---
name: {agent_name}
description: {description}
tools:
model: inherit
color:
---

{content}"""
            
            # Create output directory structure
            output_dir = self.with_frontmatter_dir / relative_path.parent
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # Write the new file
            output_file = output_dir / file_path.name
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(frontmatter)
            
            print(f"✓ Processed: {relative_path} -> {agent_name}")
            return True
            
        except Exception as e:
            print(f"✗ Error processing {file_path}: {e}")
            return False
    
    def process_all_agents(self) -> Dict[str, int]:
        """Process all agent files in the prompts-only directory"""
        stats = {"processed": 0, "failed": 0, "skipped": 0}
        
        if not self.prompts_only_dir.exists():
            print(f"Error: {self.prompts_only_dir} does not exist")
            return stats
        
        # Find all .md files
        md_files = list(self.prompts_only_dir.rglob("*.md"))
        
        if not md_files:
            print("No .md files found in prompts-only directory")
            return stats
        
        print(f"Found {len(md_files)} agent files to process...")
        
        for file_path in md_files:
            # Get relative path from prompts-only directory
            relative_path = file_path.relative_to(self.prompts_only_dir)
            
            if self.process_agent_file(file_path, relative_path):
                stats["processed"] += 1
            else:
                stats["failed"] += 1
        
        return stats
    
    def check_ollama_connection(self) -> bool:
        """Check if Ollama is running and model is available"""
        try:
            # Check if Ollama is running
            response = requests.get(f"{self.ollama.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            
            # Check if the model is available
            models = response.json().get("models", [])
            model_names = [model["name"] for model in models]
            
            if self.ollama.model not in model_names:
                print(f"Model {self.ollama.model} not found. Available models: {model_names}")
                return False
            
            print(f"✓ Ollama is running with model: {self.ollama.model}")
            return True
            
        except Exception as e:
            print(f"✗ Cannot connect to Ollama: {e}")
            print("Make sure Ollama is running: ollama serve")
            print(f"And the model is installed: ollama pull {self.ollama.model}")
            return False


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate Claude Code sub-agent configurations")
    parser.add_argument("--repo-path", default=".", help="Path to the repository")
    parser.add_argument("--model", default="llama3.2", help="Ollama model to use")
    parser.add_argument("--check-only", action="store_true", help="Only check Ollama connection")
    
    args = parser.parse_args()
    
    generator = AgentConfigGenerator(args.repo_path, args.model)
    
    # Check Ollama connection
    if not generator.check_ollama_connection():
        return 1
    
    if args.check_only:
        print("Ollama connection successful!")
        return 0
    
    # Process all agents
    print("\nProcessing agents...")
    stats = generator.process_all_agents()
    
    print(f"\n=== Summary ===")
    print(f"Processed: {stats['processed']}")
    print(f"Failed: {stats['failed']}")
    print(f"Skipped: {stats['skipped']}")
    
    if stats['processed'] > 0:
        print(f"\n✓ Generated configurations in: {generator.with_frontmatter_dir}")
    
    return 0 if stats['failed'] == 0 else 1


if __name__ == "__main__":
    exit(main())
