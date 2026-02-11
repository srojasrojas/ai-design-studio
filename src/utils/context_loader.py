"""Utility to load company context from JSON files."""
import json
from pathlib import Path
from typing import Optional

from src.models.company_context import CompanyContext


def load_company_context(filepath: str) -> CompanyContext:
    """
    Load a company context from a JSON file.
    
    Args:
        filepath: Path to the JSON file containing company context
        
    Returns:
        CompanyContext object
        
    Example:
        context = load_company_context("examples/company_contexts/clinica_salud_plus.json")
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return CompanyContext.model_validate(data)


def save_company_context(context: CompanyContext, filepath: str) -> None:
    """
    Save a company context to a JSON file.
    
    Args:
        context: CompanyContext object to save
        filepath: Path where to save the JSON file
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(
            context.model_dump(mode='json'),
            f,
            indent=2,
            ensure_ascii=False
        )


def list_available_contexts(directory: str = "examples/company_contexts") -> list[dict]:
    """
    List all available company contexts in a directory.
    
    Args:
        directory: Directory to search for JSON context files
        
    Returns:
        List of dicts with context information
    """
    contexts = []
    path = Path(directory)
    
    if not path.exists():
        return contexts
    
    for json_file in path.glob("*.json"):
        try:
            context = load_company_context(str(json_file))
            contexts.append({
                "file": json_file.name,
                "id": context.id,
                "company_name": context.company_name,
                "industry": context.industry,
                "scenes_count": len(context.typical_scenes)
            })
        except Exception as e:
            print(f"Error loading {json_file}: {e}")
    
    return contexts


if __name__ == "__main__":
    # Example usage
    print("=== Contextos de empresa disponibles ===\n")
    
    contexts = list_available_contexts()
    for ctx in contexts:
        print(f"📁 {ctx['file']}")
        print(f"   ID: {ctx['id']}")
        print(f"   Empresa: {ctx['company_name']}")
        print(f"   Industria: {ctx['industry']}")
        print(f"   Escenas disponibles: {ctx['scenes_count']}")
        print()
    
    # Load and show details of one
    if contexts:
        print("\n=== Detalle del primer contexto ===\n")
        context = load_company_context(f"examples/company_contexts/{contexts[0]['file']}")
        print(f"Empresa: {context.company_name}")
        print(f"Colores: {', '.join(context.color_palette)}")
        print(f"\nEscenas típicas:")
        for scene in context.typical_scenes:
            print(f"  - {scene.name}: {scene.description}")
