import ollama
from langdetect import detect, DetectorFactory
from config import Config

DetectorFactory.seed = 0

class HindiTranslator:
    def __init__(self):
        self.client = ollama.Client(Config.OLLAMA_BASE_URL)
    
    def detect_language(self, text: str) -> str:
        """Detect input language"""
        try:
            return detect(text)
        except:
            return 'en'
    
    def translate_to_english(self, hindi_text: str) -> str:
        """Translate Hindi text to English using phi"""
        try:
            # Simple prompt that works well with phi
            prompt = f"Translate this Hindi text to English: '{hindi_text}'"
            
            response = self.client.chat(
                model=Config.MAIN_MODEL,
                messages=[{'role': 'user', 'content': prompt}],
                options={
                    'temperature': 0.1,
                    'num_predict': 100
                }
            )
            
            translation = response['message']['content'].strip()
            
            # Clean common phi response patterns
            if 'English translation:' in translation:
                translation = translation.split('English translation:')[-1].strip()
            if 'Translation:' in translation:
                translation = translation.split('Translation:')[-1].strip()
            if 'English:' in translation:
                translation = translation.split('English:')[-1].strip()
                
            return translation
            
        except Exception as e:
            print(f"Translation error: {e}")
            return hindi_text  # Return original if translation fails
    
    def translate_to_hindi(self, english_text: str) -> str:
        """Translate English text to Hindi using phi"""
        try:
            prompt = f"Translate this English text to Hindi: '{english_text}'"
            
            response = self.client.chat(
                model=Config.MAIN_MODEL,
                messages=[{'role': 'user', 'content': prompt}],
                options={
                    'temperature': 0.1,
                    'num_predict': 100
                }
            )
            
            translation = response['message']['content'].strip()
            
            # Clean response
            if 'Hindi translation:' in translation:
                translation = translation.split('Hindi translation:')[-1].strip()
            if 'Translation:' in translation:
                translation = translation.split('Translation:')[-1].strip()
            if 'Hindi:' in translation:
                translation = translation.split('Hindi:')[-1].strip()
                
            return translation
            
        except Exception as e:
            print(f"Translation error: {e}")
            return english_text
    
    def process_input(self, user_input: str) -> tuple:
        """Process user input and return translated text and detected language"""
        if not user_input.strip():
            return "", "en"
        
        detected_lang = self.detect_language(user_input)
        
        if detected_lang == 'hi':
            print(f"Detected Hindi input: {user_input}")
            translated_text = self.translate_to_english(user_input)
            print(f"Translated to English: {translated_text}")
            return translated_text, 'hi'
        else:
            return user_input, 'en'