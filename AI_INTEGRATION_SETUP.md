# AI Integration Setup Guide

This guide explains how to connect your development version to real AI services instead of using mock responses.

## Current Status

The application currently uses **mock AI responses** for development. You can enable real AI integration by setting up API credentials.

## Option 1: OpenAI API (Recommended)

### Steps:
1. Get an OpenAI API key from [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Copy `backend/.env.example` to `backend/.env`
3. Add your API key:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```
4. Restart the backend server

### Benefits:
- Direct access to GPT models
- Reliable API with good documentation
- Supports intent analysis and SQL generation

## Option 2: GitHub Copilot Integration (Experimental)

### Steps:
1. Generate a GitHub Personal Access Token at [https://github.com/settings/personal-access-tokens](https://github.com/settings/personal-access-tokens)
2. Add the token to your `.env` file:
   ```
   GITHUB_TOKEN=ghp_your-actual-token-here
   ```
3. Restart the backend server

### Benefits:
- Uses your existing GitHub Copilot subscription
- No additional API costs
- Integrated with your GitHub account

## Verification

Once configured, you'll see different log messages:
- **Mock mode**: `"Using mock AI mode for development"`
- **Real AI**: `"Using OpenAI API for real AI integration"` or `"GitHub token found - GitHub Copilot integration available"`

## Features with Real AI

When real AI is enabled, the analytics dashboard will:
- Analyze query intent using AI models
- Generate SQL queries intelligently
- Provide more accurate responses
- Handle complex analytics requests better

## Fallback Behavior

If real AI fails for any reason, the system automatically falls back to mock responses, ensuring the application continues to work.

## Troubleshooting

### "No AI API keys found. Using mock mode."
- Check that your `.env` file exists in the `backend/` directory
- Verify your API key is correct and properly formatted
- Restart the backend server after making changes

### API Key Issues
- OpenAI keys start with `sk-`
- GitHub tokens start with `ghp_` or `github_pat_`
- Make sure there are no extra spaces or quotes around the key

### Dependencies
If you get import errors, install missing packages:
```bash
cd backend
pip install openai aiohttp python-dotenv
```
