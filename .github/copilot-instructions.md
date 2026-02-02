# AI Content Generator - GitHub Copilot Rules

> Rules for GitHub Copilot when working on the AI Content Generator codebase.
> For detailed development rules, see [.agent/rules/RULES.md](../.agent/rules/RULES.md)

---

## 📦 Package Structure

```
src/ai_content/
├── core/           # Protocols, Registry, Result, Exceptions
├── config/         # Pydantic Settings
├── providers/      # Provider implementations (Google, AIMLAPI, Kling)
├── presets/        # Music and video style presets
├── pipelines/      # Orchestration (future)
├── utils/          # Shared utilities
└── cli/            # Typer CLI
```

**Import Direction**: `cli` → `pipelines` → `providers` → `core` + `config`

---

## 🎯 Core Principles

### 1. Async-First Architecture
**ALL I/O operations MUST be async**

```python
# ✅ Correct
async def generate(self, prompt: str) -> GenerationResult:
    async with httpx.AsyncClient() as client:
        response = await client.post(...)

# ❌ Wrong - Never use blocking I/O
def generate(self, prompt: str) -> GenerationResult:
    response = requests.post(...)  # Blocking!
```

### 2. Type Safety with Protocols
**Use Python Protocols for interfaces (structural subtyping)**

```python
# ✅ Correct - Protocol + @runtime_checkable
from typing import Protocol, runtime_checkable

@runtime_checkable
class MusicProvider(Protocol):
    @property
    def name(self) -> str: ...
    
    async def generate(self, prompt: str, **kwargs) -> GenerationResult: ...

# ❌ Wrong - Don't use ABC inheritance
from abc import ABC, abstractmethod

class MusicProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str) -> GenerationResult: ...
```

**Why Protocols?**: They enable structural typing (duck typing with type safety) and don't require inheritance.

### 3. Registry Pattern for Providers
**All providers MUST register via decorator**

```python
# ✅ Correct
from ai_content.core.registry import ProviderRegistry

@ProviderRegistry.register_music("my_provider")
class MyMusicProvider:
    name = "my_provider"
    supports_vocals = True
    supports_realtime = False
    supports_reference_audio = False
    
    async def generate(self, prompt: str, **kwargs) -> GenerationResult:
        ...

# ❌ Wrong - Never manually register
ProviderRegistry._music_providers["my_provider"] = MyMusicProvider
```

### 4. Result Objects Over Exceptions
**Use `GenerationResult` with `success=False` for expected failures**

```python
from ai_content.core.result import GenerationResult
from ai_content.core.exceptions import RateLimitError

# ✅ Correct
async def generate(...) -> GenerationResult:
    try:
        # ... perform API call ...
        return GenerationResult(
            success=True,
            provider=self.name,
            content_type="music",
            file_path=output_path,
        )
    except RateLimitError as e:
        return GenerationResult(
            success=False,
            provider=self.name,
            content_type="music",
            error=f"Rate limit exceeded: {e}",
        )

# ❌ Wrong - Don't raise for expected conditions
async def generate(...) -> GenerationResult:
    if rate_limited:
        raise GenerationException("Rate limit exceeded")  # Bad!
```

**Why?**: Result objects make error handling explicit and composable.

### 5. Pydantic for Configuration
**All settings use Pydantic models**

```python
from pydantic import Field
from pydantic_settings import BaseSettings

# ✅ Correct
class MyProviderSettings(BaseSettings):
    api_key: str = Field(default="", alias="MY_PROVIDER_API_KEY")
    timeout: int = 30
    max_retries: int = 3
    
    class Config:
        env_prefix = "MY_PROVIDER_"

# ❌ Wrong - Don't use raw dicts or os.environ directly
config = {
    "api_key": os.environ.get("MY_PROVIDER_API_KEY"),
    "timeout": 30,
}
```

### 6. UTC Datetimes Always
**Always use timezone-aware UTC datetimes**

```python
from datetime import datetime, timezone

# ✅ Correct
created_at = datetime.now(timezone.utc)

# ❌ Wrong - Deprecated and naive
created_at = datetime.utcnow()  # Deprecated in Python 3.12+
created_at = datetime.now()     # Not timezone-aware
```

---

## ✅ Provider Implementation Checklist

When implementing a new provider, ensure:

- [ ] Created file in `src/ai_content/providers/{category}/{provider_name}.py`
- [ ] Implements appropriate Protocol (`MusicProvider`, `VideoProvider`, `ImageProvider`)
- [ ] Added `@ProviderRegistry.register_{type}("{name}")` decorator
- [ ] Added property flags: `name`, `supports_vocals`, `supports_realtime`, etc.
- [ ] Implemented `async def generate(...)` with proper signature
- [ ] Returns `GenerationResult` for all outcomes (success and failure)
- [ ] Created settings class if provider needs API keys/configuration
- [ ] Imported in `providers/{category}/__init__.py` to trigger registration
- [ ] Added unit tests in `tests/unit/test_providers.py`
- [ ] Updated CLI if new provider-specific flags needed
- [ ] Added documentation in provider docstring

---

## 📝 Naming Conventions

| Item | Convention | Example |
|------|------------|---------|
| Provider Class | `{Provider}{Type}Provider` | `GoogleLyriaProvider`, `MinimaxMusicProvider` |
| Settings Class | `{Provider}Settings` | `GoogleSettings`, `AIMLAPISettings` |
| Registry Name | lowercase, no hyphens | `"lyria"`, `"minimax"`, `"aimlapi"` |
| Preset Names | lowercase, hyphen-separated | `"ethiopian-jazz"`, `"cinematic-trailer"` |
| Module Names | lowercase, underscores | `google_lyria.py`, `aiml_api.py` |

---

## 📋 Logging Standards

Use structured logging with emojis for visual scanning:

```python
import logging
logger = logging.getLogger(__name__)

# ✅ Correct - Context-rich with emojis
logger.info(f"🎵 {self.name}: Generating {duration}s at {bpm} BPM")
logger.debug(f"   Prompt: {prompt[:50]}...")
logger.warning(f"⚠️  {self.name}: Retrying after rate limit (attempt {retry}/3)")
logger.error(f"❌ {self.name} generation failed: {e}")

# ❌ Wrong - No context, hard to scan
logger.info("generating music")
logger.error("failed")
```

**Emoji Convention**:
- 🎵 Music operations
- 🎬 Video operations
- 🖼️  Image operations
- ⚠️  Warnings
- ❌ Errors
- ✅ Success

---

## 🔥 Error Handling

Use custom exceptions from `ai_content.core.exceptions`:

| Exception | When to Use | Include |
|-----------|-------------|---------|
| `ProviderError` | General provider failures | Error message, provider name |
| `RateLimitError` | Rate limit exceeded | `retry_after` seconds |
| `AuthenticationError` | API key invalid/missing | Which key is missing |
| `GenerationError` | Content generation failed | Specific failure reason |
| `TimeoutError` | Operation timed out | How long it waited |
| `ConfigurationError` | Invalid or missing config | What config is wrong |

**Pattern**:
```python
from ai_content.core.exceptions import RateLimitError, AuthenticationError

# In provider code
if response.status_code == 401:
    raise AuthenticationError(f"{self.name}: Invalid API key")

if response.status_code == 429:
    retry_after = int(response.headers.get("Retry-After", 60))
    raise RateLimitError(
        f"{self.name}: Rate limit exceeded",
        retry_after=retry_after
    )
```

---

## 🧪 Testing Rules

1. **Unit tests NEVER hit real APIs** - Always mock external calls
2. **Use `pytest-asyncio`** for async test functions
3. **Mock provider clients** with `unittest.mock` or `pytest-mock`
4. **Test both success and failure paths** - Don't just test happy path
5. **Cover edge cases** with property-based tests (Hypothesis) when applicable

```python
import pytest
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_lyria_generate_success():
    """Test successful music generation"""
    provider = GoogleLyriaProvider()
    
    with patch.object(provider, '_client') as mock_client:
        mock_client.post.return_value = AsyncMock(
            status_code=200,
            json=lambda: {"audio_url": "https://example.com/music.wav"}
        )
        
        result = await provider.generate("jazz", duration_seconds=10)
        
        assert result.success
        assert result.provider == "lyria"
        assert result.content_type == "music"

@pytest.mark.asyncio
async def test_lyria_rate_limit_error():
    """Test handling of rate limit errors"""
    provider = GoogleLyriaProvider()
    
    with patch.object(provider, '_client') as mock_client:
        mock_client.post.side_effect = RateLimitError(
            "Rate limit exceeded",
            retry_after=60
        )
        
        result = await provider.generate("jazz")
        
        assert not result.success
        assert "rate limit" in result.error.lower()
```

---

## 📂 File Organization & Import Rules

**Dependency Direction** (lower layers don't import from higher layers):
```
cli → pipelines → providers → core + config
                           ↘
                            presets
```

**Rules**:
- `core/` - Never import from `providers`, `pipelines`, or `cli`
- `config/` - Never import from `providers`, `pipelines`, or `cli`
- `providers/` - Can import from `core`, `config`, `presets`
- `pipelines/` - Can import from anywhere except `cli`
- `cli/` - Can import from anywhere

**Why?**: Prevents circular dependencies and keeps architecture clean.

---

## 📚 Documentation Requirements

Every public API must have:

1. **Docstring** with Args, Returns, Raises, Example
2. **Type hints** for all parameters and return values
3. **Example usage** in docstring

```python
async def generate(
    self,
    prompt: str,
    *,
    bpm: int = 120,
    duration_seconds: int = 30,
    vocals: bool = False,
) -> GenerationResult:
    """
    Generate music from a text prompt.
    
    Args:
        prompt: Text description of the music style (e.g., "smooth jazz")
        bpm: Beats per minute (tempo), range 40-200
        duration_seconds: Length of generated audio, max 180
        vocals: Whether to include AI-generated vocals
        
    Returns:
        GenerationResult containing audio file path or error details
        
    Raises:
        AuthenticationError: If API key is invalid or missing
        RateLimitError: If rate limit is exceeded
        
    Example:
        >>> provider = GoogleLyriaProvider()
        >>> result = await provider.generate("smooth jazz", bpm=95)
        >>> if result.success:
        ...     result.save("output.wav")
    """
```

---

## 🎨 Code Style

- **Line Length**: Max 100 characters (not 88 or 120)
- **Imports**: Group by stdlib, third-party, local (use `isort`)
- **Formatting**: Use `black` with line length 100
- **Type Checking**: Use `mypy` in strict mode
- **Docstrings**: Google style

**.black.toml** (if not present):
```toml
[tool.black]
line-length = 100
target-version = ['py311']
```

---

## 🛠️ Adding a New Provider (Quick Reference)

1. **Create provider file**: `src/ai_content/providers/{category}/{name}.py`

2. **Implement the protocol**:
```python
from ai_content.core.protocols import MusicProvider
from ai_content.core.registry import ProviderRegistry
from ai_content.core.result import GenerationResult

@ProviderRegistry.register_music("my_provider")
class MyMusicProvider:
    """My music provider implementation."""
    
    name = "my_provider"
    supports_vocals = True
    supports_realtime = False
    supports_reference_audio = False
    
    async def generate(
        self,
        prompt: str,
        *,
        duration_seconds: int = 30,
        bpm: int = 120,
        vocals: bool = False,
        **kwargs
    ) -> GenerationResult:
        """Generate music from prompt."""
        try:
            # Your implementation here
            return GenerationResult(
                success=True,
                provider=self.name,
                content_type="music",
                file_path="output.wav",
            )
        except Exception as e:
            return GenerationResult(
                success=False,
                provider=self.name,
                content_type="music",
                error=str(e),
            )
```

3. **Import in `__init__.py`**:
```python
# src/ai_content/providers/music/__init__.py
from .my_provider import MyMusicProvider

__all__ = ["MyMusicProvider"]
```

4. **Add tests**:
```python
# tests/unit/test_my_provider.py
@pytest.mark.asyncio
async def test_my_provider_generate():
    provider = MyMusicProvider()
    result = await provider.generate("jazz")
    assert result.success
```

---

## 🚨 Common Mistakes to Avoid

1. ❌ **Blocking I/O in async functions**
   ```python
   # Bad
   async def generate(self):
       response = requests.get(url)  # Blocks event loop!
   
   # Good
   async def generate(self):
       async with httpx.AsyncClient() as client:
           response = await client.get(url)
   ```

2. ❌ **Raising exceptions for expected failures**
   ```python
   # Bad
   if rate_limited:
       raise RateLimitError("Rate limited")
   
   # Good
   if rate_limited:
       return GenerationResult(success=False, error="Rate limited")
   ```

3. ❌ **Missing type hints**
   ```python
   # Bad
   async def generate(prompt):
       ...
   
   # Good
   async def generate(prompt: str) -> GenerationResult:
       ...
   ```

4. ❌ **Using `datetime.utcnow()`**
   ```python
   # Bad - Deprecated
   created = datetime.utcnow()
   
   # Good
   created = datetime.now(timezone.utc)
   ```

5. ❌ **Importing providers in core modules**
   ```python
   # Bad - in core/registry.py
   from ai_content.providers.music.google_lyria import GoogleLyriaProvider
   
   # Good - providers import and register themselves
   # core/registry.py has no provider imports
   ```

---

## 📖 Reference Documentation

- **Architecture**: [docs/architecture/ARCHITECTURE.md](../docs/architecture/ARCHITECTURE.md)
- **Extending Guide**: [docs/guides/EXTENDING.md](../docs/guides/EXTENDING.md)
- **Content Guidelines**: [docs/guides/AI_CONTENT_CREATION_GUIDELINES.md](../docs/guides/AI_CONTENT_CREATION_GUIDELINES.md)
- **Full Development Rules**: [.agent/rules/RULES.md](../.agent/rules/RULES.md)

---

## 🎯 Quick Decision Tree

**When to use what:**

- Need to define an interface? → **Protocol** (not ABC)
- Need configuration? → **Pydantic Settings**
- Need to call an API? → **Async with httpx**
- Operation failed expectedly? → **Return GenerationResult(success=False)**
- Operation failed unexpectedly? → **Raise custom exception**
- Need datetime? → **datetime.now(timezone.utc)**
- Adding a provider? → **Use @ProviderRegistry.register_*** decorator**

---

**Last Updated**: February 2, 2026  
**For**: GitHub Copilot (VS Code)  
**Based On**: CLAUDE.md and .agent/rules/RULES.md
