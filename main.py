import streamlit as st
from agent import TouristGuideAgent
from translation.hindi_translator import HindiTranslator
from config import Config
from voice.speech_handler import TTSHandler

# Initialize session state
def init_session_state():
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        st.session_state.chat_history = []
        st.session_state.current_city = "Delhi"
        st.session_state.processing = False
        st.session_state.user_input = ""
        st.session_state.last_processed_input = ""
        
        # Initialize agents
        try:
            st.session_state.agent = TouristGuideAgent()
            st.session_state.tts_handler = TTSHandler()
            st.session_state.translator = HindiTranslator()
            st.session_state.agent_ready = True
        except Exception as e:
            st.error(f"Failed to initialize: {e}")
            st.session_state.agent_ready = False

def main():
    st.set_page_config(
        page_title="🇮🇳 India Tourist Guide",
        page_icon="🏛️",
        layout="wide"
    )
    
    init_session_state()
    
    st.title("🇮🇳 India Tourist Guide Chatbot")
    st.markdown("Get personalized tourist recommendations for Indian destinations!")
    
    if not st.session_state.get('agent_ready', False):
        st.error("❌ Agent initialization failed. Please check if Ollama is running.")
        return
    
    # Sidebar
    with st.sidebar:
        st.header("🗺️ Destination Settings")
        
        available_cities = Config.DEFAULT_CITIES
        st.session_state.current_city = st.selectbox(
            "Select City:", 
            options=available_cities, 
            index=0
        )
        
        st.markdown("---")
        st.header("🔊 Text-to-Speech")
        st.info("Click 🔊 button to hear responses")
        
        st.markdown("---")
        st.header("🚀 Quick Categories")
        
        # Only category buttons, no specific queries
        if st.button("🏛️ Historical", use_container_width=True, key="hist"):
            handle_quick_action("historical")
        if st.button("🎭 Cultural", use_container_width=True, key="cult"):
            handle_quick_action("cultural")
        if st.button("🍜 Food", use_container_width=True, key="food"):
            handle_quick_action("food")
        if st.button("🏖️ Adventure", use_container_width=True, key="adv"):
            handle_quick_action("adventure")
        if st.button("🛍️ Shopping", use_container_width=True, key="shop"):
            handle_quick_action("shopping")
        if st.button("🌅 Scenic", use_container_width=True, key="scene"):
            handle_quick_action("scenic")
    
    # Main content area
    display_chat_messages()
    display_input_section()

def display_chat_messages():
    """Display all chat messages"""
    if not st.session_state.chat_history:
        st.info("💡 Start by asking about tourist places in any Indian city!")
        return
        
    for i, message in enumerate(st.session_state.chat_history):
        if message['role'] == 'user':
            with st.chat_message("user"):
                st.markdown(f"**You:** {message['content']}")
                if message.get('original_language') == 'hi':
                    st.caption("🌐 Hindi input detected")
        else:
            with st.chat_message("assistant"):
                st.markdown(f"**Guide:** {message['content']}")
                if message.get('search_performed'):
                    st.caption("🔍 Includes real-time search results")
                
                # Use the improved TTS handler that reads complete responses
                audio_html = st.session_state.tts_handler.create_complete_audio_response(message['content'], 'en')
                st.components.v1.html(audio_html, height=100)

def display_input_section():
    """Display input section"""
    st.markdown("---")
    st.subheader("💬 Ask about tourist places")
    
    # Simple text input
    user_input = st.text_input(
        "Your question:",
        value=st.session_state.user_input,
        placeholder="Type your question about tourist places, hotels, attractions...",
        key="main_input",
        label_visibility="collapsed"
    )
    
    # Update session state
    st.session_state.user_input = user_input
    
    # Action buttons
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # Clear button - NO RERUN, let Streamlit handle it
        if st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat"):
            st.session_state.chat_history = []
            st.session_state.user_input = ""
            st.session_state.last_processed_input = ""
            st.session_state.processing = False
            # NO RERUN - let Streamlit's natural flow handle it
    
    with col2:
        if st.button("🚀 Get Recommendations", use_container_width=True, type="primary", key="send_message"):
            handle_send_message()

def handle_send_message():
    """Handle the send message button click"""
    user_input = st.session_state.user_input.strip()
    
    if not user_input:
        st.warning("Please enter a question")
        return
        
    if st.session_state.processing:
        st.warning("Please wait, processing previous request...")
        return
        
    # Prevent processing the same input multiple times
    if user_input == st.session_state.last_processed_input:
        st.warning("This question was already processed. Please enter a new question.")
        return
        
    process_input(user_input)

def handle_quick_action(category):
    """Handle quick action buttons"""
    if st.session_state.processing:
        st.warning("Please wait, processing previous request...")
        return
        
    query = f"best {category} places in {st.session_state.current_city}"
    process_input(query)

def process_input(user_input):
    """Process user input - SIMPLIFIED, NO RERUN"""
    if st.session_state.processing:
        return
        
    st.session_state.processing = True
    st.session_state.last_processed_input = user_input
    
    # Add user message to history
    user_message = {
        'role': 'user',
        'content': user_input,
        'timestamp': len(st.session_state.chat_history)
    }
    st.session_state.chat_history.append(user_message)
    
    # Show processing message
    with st.spinner("🔍 Searching for the best recommendations..."):
        try:
            # Process with agent
            response_data = st.session_state.agent.process_query(
                user_input, 
                st.session_state.current_city
            )
            
            # Update user message with language info
            user_message['original_language'] = response_data['input_language']
            
            # Add assistant response
            assistant_message = {
                'role': 'assistant',
                'content': response_data['response_text'],
                'timestamp': len(st.session_state.chat_history),
                'search_performed': response_data['search_performed']
            }
            st.session_state.chat_history.append(assistant_message)
            
        except Exception as e:
            error_message = {
                'role': 'assistant',
                'content': f"❌ Sorry, I encountered an error: {str(e)}",
                'timestamp': len(st.session_state.chat_history),
                'search_performed': False
            }
            st.session_state.chat_history.append(error_message)
    
    st.session_state.processing = False
    st.session_state.user_input = ""  # Clear input
    # NO RERUN - let Streamlit handle the natural flow

if __name__ == "__main__":
    main()