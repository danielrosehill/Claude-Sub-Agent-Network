# Claude Sub-Agent Network

[![Claude Code](https://img.shields.io/badge/Claude-Code-blue?style=flat-square&logo=anthropic)](https://claude.ai) [![Last Updated](https://img.shields.io/badge/Last%20Updated-September%202025-green?style=flat-square)](https://github.com/danielrosehill/Claude-Sub-Agent-Network)

![Claude Sub-Agent Network Banner](banner.png)

Collection of specialized AI agents designed for multi-agent development workflows. This repository provides ready-to-use system prompts and configurations for various development, operational, and creative tasks.

# Repository Structure

## Agents Directory

The agents are organized into two main formats to support different deployment scenarios:

## `agents/prompts-only/`

System prompts (only), organized by category:

- **Code Editing** - Comment management, refactoring, debugging
- **Copy & Writing** - Proofreading, style adherence, content creation
- **Deployment** - CI/CD, containerization, shipping assistance
- **Development** - Environment setup, containerization, dev servers
- **Documentation** - README generation, reference docs, stack documentation
- **Educational** - Learning materials, lesson writing, Q&A assistance
- **GitHub** - Repository management, collaboration, licensing
- **Ideation** - Creative thinking, design concepts, feature brainstorming
- **Operations** - Changelog management, cleanup, progress tracking
- **Project Management** - Scope definition, project oversight
- **Security** - PII scanning, security auditing
- **SEO** - Search optimization, AI-friendly content
- **System Administration** - Linux management, Docker, environment setup
- **UX/UI** - Design assistance, responsive auditing, typography
- **Web Development** - Frontend optimization, mobile-friendly auditing
- **Jokes & Personalities** - Entertaining agent personas for variety

## `agents/with-frontmatter/`

System prompts with added Claude Desktop CLI-compatible frontmatter for direct import.


### Helper Tools

#### `helpers/agent-config-writer.md`

Public integration for converting rough agent ideas into more developed system prompts:

#### `helpers/format-converter.md`
Converts system prompts to Claude Desktop CLI format:
- Adds compliant frontmatter with metadata
- Generates proper agent configurations


### Agent Index & Management

- **`agents.json`** - Complete catalog of all agents with descriptions and categories
- **`agent_index_generator.py`** - Automated index generation from agent files
- **`scripts/agent_config_generator.py`** - Batch processing for agent configurations
