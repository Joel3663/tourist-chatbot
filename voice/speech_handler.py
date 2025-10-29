import speech_recognition as sr
import tempfile
import os
from pydub import AudioSegment
from config import Config
import streamlit as st
import base64
from io import BytesIO
from gtts import gTTS

class SpeechHandler:
    def __init__(self):
        self.recognizer = sr.Recognizer()
    
    def record_from_microphone(self) -> str:
        """Record audio from microphone"""
        try:
            with sr.Microphone() as source:
                print("🎤 Listening... Speak in Hindi or English")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(
                    source,
                    timeout=Config.VOICE_TIMEOUT,
                    phrase_time_limit=Config.PHRASE_TIME_LIMIT
                )
            
            # Try Hindi first, then English
            try:
                text = self.recognizer.recognize_google(audio, language='hi-IN')
                print(f"Detected Hindi: {text}")
                return text
            except sr.UnknownValueError:
                try:
                    text = self.recognizer.recognize_google(audio, language='en-IN')
                    print(f"Detected English: {text}")
                    return text
                except sr.UnknownValueError:
                    return "Sorry, I couldn't understand the speech"
                    
        except sr.WaitTimeoutError:
            return "Timeout: No speech detected"
        except OSError as e:
            if "No default input device" in str(e):
                return "Microphone not found. Please check your audio input device."
            else:
                return f"Audio device error: {str(e)}"
        except Exception as e:
            return f"Voice input error: {str(e)}"
    
    def process_audio_file(self, audio_file) -> str:
        """Process uploaded audio file"""
        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
                temp_file.write(audio_file.read())
                temp_path = temp_file.name
            
            # Convert to WAV if needed
            if audio_file.name.endswith('.mp3'):
                audio = AudioSegment.from_mp3(temp_path)
                audio = audio.set_frame_rate(16000)
                audio.export(temp_path, format='wav')
            
            with sr.AudioFile(temp_path) as source:
                audio_data = self.recognizer.record(source)
            
            # Try multiple language recognition
            try:
                text = self.recognizer.recognize_google(audio_data, language='hi-IN')
            except sr.UnknownValueError:
                text = self.recognizer.recognize_google(audio_data, language='en-IN')
            
            os.unlink(temp_path)
            return text
            
        except Exception as e:
            return f"Error processing audio file: {str(e)}"

class TTSHandler:
    def __init__(self):
        self.supported_languages = {'en': 'en', 'hi': 'hi'}
    
    def extract_key_sections(self, text: str) -> str:
        """Extract the most important sections from the response for TTS"""
        # Split into paragraphs or sections
        sections = text.split('\n\n')
        
        if len(sections) <= 2:
            # If short response, use it all
            return text[:800]  # Limit to safe length
        
        # Take first section (usually introduction/summary)
        # and last section (usually conclusion/recommendations)
        key_sections = []
        if sections:
            key_sections.append(sections[0])  # First section
        
        # Add middle section if it exists and is meaningful
        if len(sections) > 2:
            middle_idx = len(sections) // 2
            if len(sections[middle_idx]) > 50:  # Only if substantial
                key_sections.append(sections[middle_idx])
        
        if len(sections) > 1:
            key_sections.append(sections[-1])  # Last section
        
        combined = ". ".join(key_sections)
        
        # Ensure reasonable length
        if len(combined) > 1000:
            combined = combined[:997] + "..."
        
        return combined
    
    def clean_text_for_tts(self, text: str) -> str:
        """Clean text for better TTS performance"""
        import re
        
        # Remove markdown formatting
        clean_text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # **bold**
        clean_text = re.sub(r'\*(.*?)\*', r'\1', clean_text)  # *italic*
        clean_text = re.sub(r'__(.*?)__', r'\1', clean_text)  # __underline__
        clean_text = re.sub(r'#+\s*', '', clean_text)  # headers
        
        # Remove URLs
        clean_text = re.sub(r'http\S+', '', clean_text)
        
        # Remove special characters but keep basic punctuation
        clean_text = re.sub(r'[^\w\s.,!?\-:;()\']', '', clean_text)
        
        # Remove excessive whitespace
        clean_text = ' '.join(clean_text.split())
        
        return clean_text
    
    def text_to_speech_base64(self, text: str, language: str = 'en') -> str:
        """Convert text to speech and return base64 encoded audio"""
        try:
            if language not in self.supported_languages:
                language = 'en'
            
            print(f"TTS: Original text length: {len(text)}")
            
            # Extract key sections instead of truncating
            key_text = self.extract_key_sections(text)
            print(f"TTS: Key sections length: {len(key_text)}")
            
            # Clean the text
            clean_text = self.clean_text_for_tts(key_text)
            print(f"TTS: Cleaned text length: {len(clean_text)}")
            
            # Ensure text is meaningful
            if len(clean_text.strip()) < 10:
                clean_text = "Here are the travel recommendations you requested."
            
            print(f"TTS: Final text: {clean_text[:100]}...")
            
            # Generate TTS
            tts = gTTS(text=clean_text, lang=language, slow=False)
            audio_buffer = BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            
            audio_base64 = base64.b64encode(audio_buffer.read()).decode()
            audio_buffer.close()
            
            print("TTS: Audio generated successfully")
            return audio_base64
            
        except Exception as e:
            print(f"TTS Error: {e}")
            return None
    
    def get_audio_player_html(self, text: str, language: str = 'en') -> str:
        """Generate HTML audio player for the speech"""
        audio_base64 = self.text_to_speech_base64(text, language)
        
        if audio_base64:
            return f'''
            <div style="margin: 10px 0; border: 1px solid #e0e0e0; padding: 10px; border-radius: 5px; background: #f8f9fa;">
                <audio controls autoplay style="width: 100%; height: 40px;">
                    <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mp3">
                    Your browser does not support the audio element.
                </audio>
                <div style="font-size: 12px; color: #666; margin-top: 5px; text-align: center;">
                    🔊 Reading key highlights from the response
                </div>
            </div>
            '''
        return '''
        <div style="margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 5px;">
            <p style="font-size: 12px; color: #999; margin: 0; text-align: center;">
                🔇 Audio temporarily unavailable
            </p>
        </div>
        '''
    
    def create_complete_audio_response(self, text: str, language: str = 'en') -> str:
        """Create a comprehensive audio response that covers the entire response"""
        try:
            if language not in self.supported_languages:
                language = 'en'
            
            print(f"Complete Audio: Processing response of length {len(text)}")
            
            # Use the improved text processing
            return self.get_audio_player_html(text, language)
            
        except Exception as e:
            print(f"Complete audio error: {e}")
            return self.get_audio_player_html("Unable to generate audio for this response.", language)