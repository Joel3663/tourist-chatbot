import ollama
import json
from typing import Dict, List
from config import Config

class ResponseGenerator:
    def __init__(self):
        self.client = ollama.Client(Config.OLLAMA_BASE_URL)
    
    def generate_recommendations(self, user_query: str, search_data: Dict, city: str = None) -> str:
        """Generate tourist recommendations optimized for phi model"""
        
        search_context = self._prepare_search_context(search_data)
        
        # Optimized prompt for phi model
        prompt = f"""User asks: {user_query}
Location: {city if city else 'India'}

Available information: {search_context}

Provide helpful tourist recommendations. Focus on key attractions, practical tips, and be concise."""
        
        try:
            response = self.client.chat(
                model=Config.MAIN_MODEL,
                messages=[
                    {
                        'role': 'system',
                        'content': 'You are a tourist guide. Give clear, practical travel advice. Keep responses focused and helpful.'
                    },
                    {
                        'role': 'user', 
                        'content': prompt
                    }
                ],
                options={
                    'temperature': 0.7,
                    'num_predict': 250,  # Good length for phi
                    'top_k': 40,
                    'top_p': 0.9
                }
            )
            return response['message']['content']
        except Exception as e:
            print(f"Phi model error: {e}")
            return self._get_fallback_response(user_query, city, search_data)
    
    def _prepare_search_context(self, search_data: Dict) -> str:
        """Prepare search data as context"""
        context_parts = []
        
        if search_data.get('success') and search_data.get('results'):
            for i, result in enumerate(search_data['results'][:3]):
                title = result.get('title', '')
                desc = result.get('description', '')
                if title and desc:
                    context_parts.append(f"{title}: {desc}")
        
        elif search_data.get('places'):
            for i, place in enumerate(search_data['places'][:3]):
                title = place.get('title', '')
                desc = place.get('description', '')
                if title and desc:
                    context_parts.append(f"{title}: {desc}")
        
        return ". ".join(context_parts) if context_parts else "General travel information available."
    
    def _get_fallback_response(self, user_query: str, city: str = None, search_data: Dict = None) -> str:
        """Provide fallback recommendations"""
        location = city if city else "India"
        
        # Enhanced fallback responses
        fallback_responses = {
            "Delhi": """**Delhi Travel Recommendations:**

*Historical Sites:*
• Red Fort - Mughal architecture, light show in evenings
• Qutub Minar - UNESCO World Heritage site
• India Gate - War memorial, beautiful at night
• Humayun's Tomb - Precursor to Taj Mahal

*Cultural & Religious:*
• Lotus Temple - Bahá'í House of Worship
• Akshardham Temple - Modern Hindu temple complex
• Jama Masjid - India's largest mosque

*Markets & Food:*
• Chandni Chowk - Old Delhi market, street food
• Paranthe Wali Gali - Famous for stuffed parathas
• Connaught Place - Shopping and restaurants

*Tips:* Use metro for transportation, try street food cautiously, carry water.""",

            "Mumbai": """**Mumbai Travel Guide:**

*Famous Landmarks:*
• Gateway of India - Historic arch monument
• Marine Drive - 3.6km coastal road, sunset views
• Chhatrapati Shivaji Terminus - UNESCO heritage station

*Cultural Sites:*
• Elephanta Caves - Rock-cut cave temples
• Siddhivinayak Temple - Popular Ganesha temple
• Haji Ali Dargah - Mosque on islet

*Entertainment:*
• Juhu Beach - Sunset, street food
• Bollywood studios - Film city tours
• Colaba Causeway - Shopping street

*Local Tips:* Try vada pav, use local trains, visit during Nov-Feb for best weather.""",

            "Jaipur": """**Jaipur (Pink City) Highlights:**

*Forts & Palaces:*
• Amer Fort - Hilltop fort with elephant rides
• City Palace - Royal residence and museum
• Hawa Mahal - Palace of winds with 953 windows
• Jal Mahal - Water palace in Man Sagar Lake

*Cultural Sites:*
• Jantar Mantar - Astronomical observatory
• Albert Hall Museum - Oldest museum in Rajasthan

*Shopping:*
• Johari Bazaar - Jewelry and gems
• Bapu Bazaar - Traditional handicrafts
• Tripolia Bazaar - Lac jewelry, textiles

*Local Experiences:* Elephant ride at Amer Fort, traditional Rajasthani thali, puppet shows.""",

            "Goa": """**Goa Beach Paradise:**

*Popular Beaches:*
• Calangute - Queen of beaches, water sports
• Baga - Nightlife, shacks, dolphin trips
• Anjuna - Flea market, rocky shoreline
• Palolem - Scenic, peaceful, dolphin spotting

*Historical Sites:*
• Basilica of Bom Jesus - UNESCO site with St. Francis Xavier's relics
• Fort Aguada - Portuguese fort, lighthouse
• Se Cathedral - Largest church in Asia

*Activities:*
• Water sports - parasailing, jet skiing
• Spice plantation tours
• River cruises on Mandovi River
• Casino cruises

*Food & Nightlife:* Seafood shacks, beach parties, feni (local liquor), night markets."""
        }
        
        default_response = f"""**Travel Recommendations for {location}:**

Based on available information, here are some general suggestions:

*Must-Visit Places:* Historical monuments, local markets, cultural centers, and natural attractions.

*Local Experiences:* Try authentic local cuisine, visit popular shopping areas, explore cultural sites.

*Practical Tips:* 
• Best time to visit: October to March
• Transportation: Use local transport or taxis
• Accommodation: Book in advance during peak season
• Food: Try local specialties and street food

For specific information about "{user_query}", I recommend checking recent travel guides or official tourism websites."""

        return fallback_responses.get(location, default_response)