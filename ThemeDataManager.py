# Theme Creator Plugin for Cura
# Copyright (C) 2025 HellAholic
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published
# by the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

import os
import json
from typing import Dict, Any, Optional
from .ThemeConfigLoader import ThemeConfigLoader

class ThemeDataManager:
    """Manages theme data operations including loading, saving, and validation."""
    
    def __init__(self):
        self.config_loader = ThemeConfigLoader()
        self.default_theme_structure = self._getDefaultThemeStructure()
    
    def _getDefaultThemeStructure(self) -> Dict[str, Any]:
        """Get the default theme structure built from configuration file."""
        # Build structure from configuration instead of hardcoding
        structure = {
            "metadata": {
                "name": "Custom Theme",
                "inherits": "cura-light"
            },
            "fonts": {},
            "base_colors": {},
            "colors": {},
            "sizes": {}
        }
        
        # Initialize fonts using configuration defaults
        font_categories = self.config_loader.get_font_categories()
        for category_name, font_items in font_categories:
            for font_item in font_items:
                font_key = font_item["key"]
                structure["fonts"][font_key] = self.config_loader.get_default_font_value(font_key)
        
        # Initialize colors using configuration defaults
        color_categories = self.config_loader.get_color_categories()
        for category_name, color_items, is_base_colors in color_categories:
            target_section = "base_colors" if is_base_colors else "colors"
            
            for color_item in color_items:
                color_key = color_item["key"]
                structure[target_section][color_key] = self.config_loader.get_default_color_value(color_key)
        
        # Initialize sizes using configuration defaults
        size_categories = self.config_loader.get_size_categories()
        for category_name, size_items in size_categories:
            for size_item in size_items:
                size_key = size_item["key"]
                structure["sizes"][size_key] = self.config_loader.get_default_size_value(size_key)
        
        return structure
    
    def createNewTheme(self, name: str) -> Dict[str, Any]:
        """Create a new theme with the given name."""
        theme = self.default_theme_structure.copy()
        theme["metadata"]["name"] = name
        return theme
    
    def loadThemeFromFile(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Load a theme from a JSON file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                theme_data = json.load(f)
            return self.validateTheme(theme_data)
        except Exception as e:
            raise Exception(f"Failed to load theme: {str(e)}")
    
    def saveThemeToFile(self, theme_data: Dict[str, Any], file_path: str) -> bool:
        """Save a theme to a JSON file."""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(theme_data, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            raise Exception(f"Failed to save theme: {str(e)}")
    
    def validateTheme(self, theme_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize theme data structure."""
        validated_theme = self.default_theme_structure.copy()
        
        # Merge provided data with defaults
        if isinstance(theme_data, dict):
            for section in ["metadata", "fonts", "base_colors", "colors", "sizes"]:
                if section in theme_data and isinstance(theme_data[section], dict):
                    if section in validated_theme:
                        validated_theme[section].update(theme_data[section])
                    else:
                        validated_theme[section] = theme_data[section]
        
        return validated_theme
    
    def _sanitizeFileName(self, filename: str) -> str:
        """Sanitize a filename for safe filesystem use."""
        # Replace invalid characters with hyphens
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            filename = filename.replace(char, '-')
        
        # Replace spaces with hyphens and convert to lowercase
        filename = filename.replace(' ', '-').lower()
        
        # Remove multiple consecutive hyphens
        while '--' in filename:
            filename = filename.replace('--', '-')
        
        # Remove leading/trailing hyphens
        filename = filename.strip('-')
        
        # Ensure minimum length
        if not filename:
            filename = "custom-theme"
        
        return filename
