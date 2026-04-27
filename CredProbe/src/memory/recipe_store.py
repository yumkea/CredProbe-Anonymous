import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
from src.config.settings import settings

# MVP implementation: simple memory store backed by a local JSON file.
# In a production system this would use ChromaDB or Milvus.
class RecipeStore:
    def __init__(self, store_path: str = "memory_store.json"):
        self.store_path = Path(store_path)
        self.logger = logging.getLogger("RecipeStore")
        # Ensure parent directory exists (treat store_path as a file path)
        self.store_path.parent.mkdir(parents=True, exist_ok=True)
        self.data = self._load()

    def _load(self) -> List[Dict]:
        if not self.store_path.exists():
            return []
        try:
            content = self.store_path.read_text()
            if not content.strip():
                return []
            return json.loads(content)
        except Exception:
            return []

    def _save(self):
        self.store_path.write_text(json.dumps(self.data, indent=2))
        
    def _get_embedding(self, text: str) -> List[float]:
        """
        [Pending Implementation]
        This would call OpenAI Embeddings or HuggingFace to get a vector.
        For draft compliance, we define the interface.
        """
        # return openai.embeddings.create(input=[text], model="text-embedding-3-small").data[0].embedding
        return [0.0] * 1536

    def search_vector(self, query: str) -> Optional[Dict]:
        """
        Semantic search interface.
        """
        # query_vec = self._get_embedding(query)
        # best_dot_product = -1
        # ... vector search logic ...
        return None

    def search_no_count(self, key_type: str, key_keys: List[str]) -> Optional[Dict]:
        """
        Search without incrementing hit_count. Used for internal queries like existence checks.
        """
        for item in self.data:
            if item["key_type"] == key_type:
                stored_keys = set(item["key_keys"])
                query_keys = set(key_keys)
                if stored_keys == query_keys:
                    return item
        return None

    def search(self, key_type: str, key_keys: List[str]) -> Optional[Dict]:
        """
        Heuristic Search (Exact Match on Type + Keys).
        Effectively a 'hash' search for exact schema matches.
        Increments hit_count when a recipe is found.
        """
        for item in self.data:
            if item["key_type"] == key_type:
                stored_keys = set(item["key_keys"])
                query_keys = set(key_keys)
                if stored_keys == query_keys:
                    self.logger.info(f"Hit recipe for {key_type}")
                    # Increment hit count
                    item["hit_count"] = item.get("hit_count", 0) + 1
                    self._save()
                    return item
        return None

    def add_recipe(self, key_type: str, key_keys: List[str], code_template: str, commands: List[str] | None = None, template_variables: List[str] | None = None, original_code: str | None = None):
        """
        Save successful recipe.
        """
        description = f"Method to verify {key_type} with keys {key_keys}"
        # vector = self._get_embedding(description)
        
        # Simple Dedup
        if self.search(key_type, key_keys):
            return 

        self.logger.info(f"Learning new recipe for {key_type}...")
        new_recipe = {
            "key_type": key_type,
            "key_keys": key_keys,
            "code_template": code_template,
            "original_code": original_code,
            "template_variables": template_variables or [],
            "commands": commands or [],
            "description": description,
            "hit_count": 0,
            "success_count": 1
            # "embedding": vector
        }
        self.data.append(new_recipe)
        self._save()

    def increment_success_count(self, key_type: str, key_keys: List[str]) -> bool:
        """
        Increment success_count for an existing recipe (called after verification passes).
        Returns True if found and updated, False otherwise.
        """
        for item in self.data:
            if item["key_type"] == key_type:
                stored_keys = set(item["key_keys"])
                query_keys = set(key_keys)
                if stored_keys == query_keys:
                    item["success_count"] = item.get("success_count", 1) + 1
                    self._save()
                    self.logger.info(f"Updated success_count for {key_type} to {item['success_count']}")
                    return True
        return False

    def increment_hit_count(self, key_type: str, key_keys: List[str]) -> bool:
        """
        Manually increment hit_count for an existing recipe (used separately from search).
        Returns True if found and updated, False otherwise.
        """
        for item in self.data:
            if item["key_type"] == key_type:
                stored_keys = set(item["key_keys"])
                query_keys = set(key_keys)
                if stored_keys == query_keys:
                    item["hit_count"] = item.get("hit_count", 0) + 1
                    self._save()
                    self.logger.info(f"Updated hit_count for {key_type} to {item['hit_count']}")
                    return True
        return False
