"""Utility to discover available models in the OpenAI API."""
import asyncio
from typing import Optional
from openai import AsyncOpenAI


async def list_available_models(api_key: str, filter_prefix: Optional[str] = None) -> list[str]:
    """
    List all models available in your OpenAI account.
    
    Args:
        api_key: OpenAI API key
        filter_prefix: Optional prefix to filter models (e.g., "dall-e", "gpt")
        
    Returns:
        List of model IDs available
    """
    client = AsyncOpenAI(api_key=api_key)
    models = await client.models.list()
    
    model_ids = [m.id for m in models.data]
    
    if filter_prefix:
        model_ids = [m for m in model_ids if m.startswith(filter_prefix)]
    
    return sorted(model_ids)


async def list_image_models(api_key: str) -> list[str]:
    """
    List image generation models available.
    Filters for known image model prefixes.
    """
    client = AsyncOpenAI(api_key=api_key)
    models = await client.models.list()
    
    # Known image model prefixes
    image_prefixes = ("dall-e", "gpt-image", "image")
    
    image_models = [
        m.id for m in models.data 
        if any(m.id.lower().startswith(prefix) for prefix in image_prefixes)
    ]
    
    return sorted(image_models)


def list_models_sync(api_key: str, filter_prefix: Optional[str] = None) -> list[str]:
    """Synchronous wrapper for list_available_models."""
    return asyncio.run(list_available_models(api_key, filter_prefix))


def list_image_models_sync(api_key: str) -> list[str]:
    """Synchronous wrapper for list_image_models."""
    return asyncio.run(list_image_models(api_key))


# CLI usage
if __name__ == "__main__":
    import os
    import sys
    import argparse
    import json
    
    parser = argparse.ArgumentParser(description="List available OpenAI models")
    parser.add_argument(
        "--config",
        help="Path to config JSON file with openai_api_key"
    )
    args = parser.parse_args()
    
    # Try to get API key from config file or environment
    api_key = None
    if args.config:
        try:
            with open(args.config, 'r', encoding='utf-8') as f:
                config = json.load(f)
            api_key = config.get("analysis", {}).get("openai_api_key")
        except Exception as e:
            print(f"Error loading config: {e}")
            sys.exit(1)
    
    if not api_key:
        api_key = os.environ.get("OPENAI_API_KEY")
    
    if not api_key:
        print("Error: OPENAI_API_KEY not found")
        print("Usage: python -m src.utils.model_discovery --config path/to/config.json")
        print("   or: Set OPENAI_API_KEY environment variable")
        sys.exit(1)
    
    print("=== All Available Models ===")
    all_models = list_models_sync(api_key)
    for m in all_models:
        print(f"  {m}")
    
    print("\n=== Image Models ===")
    image_models = list_image_models_sync(api_key)
    if image_models:
        for m in image_models:
            print(f"  {m}")
    else:
        print("  (No image models found with known prefixes)")
