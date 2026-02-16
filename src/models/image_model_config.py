"""Image model configurations and capabilities."""
from dataclasses import dataclass, field
from typing import Literal, Optional


ResponseFormat = Literal["url", "b64_json"]


@dataclass
class ImageModelConfig:
    """Configuration for a specific image generation model."""
    
    # Model identifier
    model_id: str
    
    # Supported sizes (width x height)
    supported_sizes: list[str] = field(default_factory=list)
    
    # Default size to use
    default_size: str = "1024x1024"
    
    # Quality options (None if not supported)
    supported_qualities: Optional[list[str]] = None
    default_quality: Optional[str] = None
    
    # Response format preference (None if not supported by model)
    response_format: Optional[ResponseFormat] = "url"
    
    # Whether the model returns a revised_prompt
    has_revised_prompt: bool = False
    
    # Max images per request
    max_n: int = 1
    
    # Additional default parameters
    extra_params: dict = field(default_factory=dict)
    
    def get_best_size(self, requested: str) -> str:
        """
        Map requested dimensions to the best supported size.
        
        Args:
            requested: Requested size like "1920x1080" or "square"
            
        Returns:
            Best matching supported size
        """
        if not self.supported_sizes:
            return self.default_size
        
        # If exact match exists, use it
        if requested in self.supported_sizes:
            return requested
        
        # Try to parse and find best aspect ratio match
        try:
            w, h = map(int, requested.lower().split('x'))
            aspect_ratio = w / h
        except (ValueError, ZeroDivisionError):
            return self.default_size
        
        # Find closest aspect ratio from supported sizes
        best_match = self.default_size
        best_diff = float('inf')
        
        for size in self.supported_sizes:
            try:
                sw, sh = map(int, size.split('x'))
                size_ratio = sw / sh
                diff = abs(aspect_ratio - size_ratio)
                if diff < best_diff:
                    best_diff = diff
                    best_match = size
            except (ValueError, ZeroDivisionError):
                continue
        
        return best_match
    
    def get_generation_params(self, size: str, quality: Optional[str] = None) -> dict:
        """
        Build generation parameters for API call.
        Does NOT include model, prompt, or n - those are set explicitly in the caller.
        
        Args:
            size: Requested size
            quality: Requested quality (optional)
            
        Returns:
            Dict of parameters for images.generate()
        """
        params = {
            "size": self.get_best_size(size),
        }
        
        # Add response_format only if model supports it
        if self.response_format is not None:
            params["response_format"] = self.response_format
        
        # Add quality if supported
        if self.supported_qualities:
            q = quality if quality in self.supported_qualities else self.default_quality
            if q:
                params["quality"] = q
        
        # Merge extra params
        params.update(self.extra_params)
        
        return params


# Pre-configured models
DALL_E_3 = ImageModelConfig(
    model_id="dall-e-3",
    supported_sizes=["1024x1024", "1792x1024", "1024x1792"],
    default_size="1024x1024",
    supported_qualities=["standard", "hd"],
    default_quality="hd",
    response_format="url",
    has_revised_prompt=True,
    max_n=1,
)

DALL_E_2 = ImageModelConfig(
    model_id="dall-e-2",
    supported_sizes=["256x256", "512x512", "1024x1024"],
    default_size="1024x1024",
    supported_qualities=None,  # DALL-E 2 doesn't support quality param
    default_quality=None,
    response_format="url",
    has_revised_prompt=False,
    max_n=10,
)

# GPT-Image-1
GPT_IMAGE_1 = ImageModelConfig(
    model_id="gpt-image-1",
    supported_sizes=["1024x1024", "1536x1024", "1024x1536"],
    default_size="1024x1024",
    supported_qualities=["low", "medium", "high"],
    default_quality="high",
    response_format="b64_json",  # Might prefer base64
    has_revised_prompt=True,
    max_n=1,
)

# GPT-Image-1.5
GPT_IMAGE_1_5 = ImageModelConfig(
    model_id="gpt-image-1.5",
    supported_sizes=[
        "1024x1024",
        "1536x1024",
        "1024x1536",
    ],
    default_size="1024x1024",
    supported_qualities=["auto", "high"],
    default_quality="high",
    response_format=None,  # Model currently doesn't support this parameter
    has_revised_prompt=True,
    max_n=1,
)

# Generic fallback for unknown models
GENERIC_IMAGE_MODEL = ImageModelConfig(
    model_id="unknown",
    supported_sizes=["1024x1024"],
    default_size="1024x1024",
    supported_qualities=None,
    default_quality=None,
    response_format="url",
    has_revised_prompt=False,
    max_n=1,
)

# Registry of known models
MODEL_REGISTRY: dict[str, ImageModelConfig] = {
    "dall-e-3": DALL_E_3,
    "dall-e-2": DALL_E_2,
    "gpt-image-1": GPT_IMAGE_1,
    "gpt-image-1.5": GPT_IMAGE_1_5,
}


def get_model_config(model_id: str) -> ImageModelConfig:
    """
    Get configuration for a model by ID.
    
    Args:
        model_id: The model identifier
        
    Returns:
        ImageModelConfig for the model (generic fallback if unknown)
    """
    if model_id in MODEL_REGISTRY:
        return MODEL_REGISTRY[model_id]
    
    # Return a generic config with the specified model_id
    config = ImageModelConfig(
        model_id=model_id,
        supported_sizes=["1024x1024"],
        default_size="1024x1024",
        response_format="url",
    )
    return config


def register_model(config: ImageModelConfig) -> None:
    """
    Register a custom model configuration.
    
    Args:
        config: The model configuration to register
    """
    MODEL_REGISTRY[config.model_id] = config
