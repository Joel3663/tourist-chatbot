from agno.tools.duckduckgo import DuckDuckGoTools
import json
import re
from typing import Dict, List

class TouristSearchTool:
    def __init__(self):
        self.ddg_tools = DuckDuckGoTools()
    
    def clean_search_results(self, text: str) -> str:
        """Clean and format search results"""
        if not text:
            return ""
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'[^\w\s\.\,\!\?\-]', '', text)
        return text.strip()
    
    def search_tourist_info(self, query: str, city: str = None) -> Dict:
        """Search for tourist information using DuckDuckGo"""
        try:
            enhanced_query = f"{query} {city} tourist places attractions travel guide" if city else f"{query} India tourism"
            
            search_results = self.ddg_tools.search(
                query=enhanced_query,
                max_results=5
            )
            
            cleaned_results = []
            for result in search_results:
                cleaned_result = {
                    'title': self.clean_search_results(result.get('title', '')),
                    'description': self.clean_search_results(result.get('description', '')),
                    'url': result.get('url', '')
                }
                cleaned_results.append(cleaned_result)
            
            return {
                'success': True,
                'query': enhanced_query,
                'results': cleaned_results
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'results': []
            }
    
    def search_city_specific_info(self, city: str, category: str = None) -> Dict:
        """Search for city-specific tourist information"""
        try:
            if category:
                query = f"{city} {category} tourist attractions places to visit"
            else:
                query = f"{city} top tourist places attractions travel guide"
            
            search_results = self.ddg_tools.search(
                query=query,
                max_results=5
            )
            
            places_info = []
            for result in search_results:
                place_info = {
                    'title': result.get('title', ''),
                    'description': self.clean_search_results(result.get('description', '')),
                    'category': category or 'General'
                }
                places_info.append(place_info)
            
            return {
                'success': True,
                'city': city,
                'category': category,
                'places': places_info
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'places': []
            }