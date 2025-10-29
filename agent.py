from agno.agent import Agent
from tools.search_tool import TouristSearchTool
from models.response_generator import ResponseGenerator
from translation.hindi_translator import HindiTranslator
from config import Config
import ollama

class TouristGuideAgent:
    def __init__(self):
        print("Initializing TouristGuideAgent...")
        
        # Verify model is available
        self.client = ollama.Client(Config.OLLAMA_BASE_URL)
        try:
            available_models = self.client.list()
            model_names = [model['name'] for model in available_models['models']]
            
            print(f"Available models: {model_names}")
            
            # Check for phi with different naming patterns
            target_model = None
            for model_name in model_names:
                if 'phi' in model_name.lower():
                    target_model = model_name
                    break
            
            if target_model:
                # Update config to use the exact model name found
                Config.MAIN_MODEL = target_model
                print(f"✅ Using model: {target_model}")
            else:
                print("❌ No phi model found. Available models:", model_names)
                if model_names:
                    Config.MAIN_MODEL = model_names[0]
                    print(f"⚠️ Using fallback model: {Config.MAIN_MODEL}")
                else:
                    raise Exception("No Ollama models available")
                
        except Exception as e:
            print(f"❌ Model verification failed: {e}")
            raise
        
        try:
            self.search_tool = TouristSearchTool()
            self.response_generator = ResponseGenerator()
            self.translator = HindiTranslator()
            
            self.agent = Agent(
                name="TouristGuide",
                model=Config.MAIN_MODEL,
                tools=[self.search_tool.search_tourist_info, self.search_tool.search_city_specific_info],
                description="A helpful tourist guide for Indian destinations"
            )
            print(f"✅ All components initialized successfully")
            
        except Exception as e:
            print(f"❌ Agent initialization failed: {e}")
            raise
    
    def process_query(self, user_input: str, city: str = None) -> dict:
        """Process user query"""
        print(f"Processing: '{user_input}' for city: {city}")
        
        try:
            # Translate if needed
            processed_input, input_language = self.translator.process_input(user_input)
            
            # Perform search
            search_results = {}
            try:
                if city:
                    search_results = self.search_tool.search_city_specific_info(city)
                else:
                    search_results = self.search_tool.search_tourist_info(processed_input, city)
                
            except Exception as search_error:
                print(f"Search error: {search_error}")
                search_results = {'success': False, 'results': []}
            
            # Generate response
            response_text = self.response_generator.generate_recommendations(
                processed_input, 
                search_results, 
                city
            )
            
            return {
                'user_input': user_input,
                'processed_input': processed_input,
                'input_language': input_language,
                'response_text': response_text,
                'city': city,
                'search_performed': search_results.get('success', False)
            }
            
        except Exception as e:
            print(f"Error in process_query: {e}")
            return {
                'user_input': user_input,
                'processed_input': user_input,
                'input_language': 'en',
                'response_text': f"I apologize, but I encountered an error. Please try again.",
                'city': city,
                'search_performed': False
            }