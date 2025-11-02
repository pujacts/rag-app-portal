import streamlit as st
import requests
import json
import uuid
from datetime import datetime
import os
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:9090")
API_KEY = os.getenv("API_KEY", "your-secure-api-key-here-change-in-production")
DEFAULT_USER_ID = os.getenv("DEFAULT_USER_ID", "user123")

class ChatAPIClient:
    def __init__(self, base_url, api_key):
        self.base_url = base_url
        self.headers = {
            "X-API-Key": api_key,
            "Content-Type": "application/json"
        }

    def create_session(self, user_id, title):
        """Create a new chat session"""
        try:
            response = requests.post(
                f"{self.base_url}/api/v1/sessions",
                headers=self.headers,
                json={"userId": user_id, "title": title},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to create session: {str(e)}")
            return None

    def get_sessions(self, user_id):
        """Get all sessions for a user"""
        try:
            response = requests.get(
                f"{self.base_url}/api/v1/sessions",
                headers=self.headers,
                params={"userId": user_id},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to fetch sessions: {str(e)}")
            return []

    def get_session(self, session_id, user_id):
        """Get a specific session"""
        try:
            response = requests.get(
                f"{self.base_url}/api/v1/sessions/{session_id}",
                headers=self.headers,
                params={"userId": user_id},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to fetch session: {str(e)}")
            return None

    def update_session(self, session_id, user_id, title):
        """Update session title"""
        try:
            response = requests.put(
                f"{self.base_url}/api/v1/sessions/{session_id}",
                headers=self.headers,
                params={"userId": user_id},
                json={"title": title},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to update session: {str(e)}")
            return None

    def toggle_favorite(self, session_id, user_id):
        """Toggle session favorite status"""
        try:
            response = requests.patch(
                f"{self.base_url}/api/v1/sessions/{session_id}/favorite",
                headers=self.headers,
                params={"userId": user_id},
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to toggle favorite: {str(e)}")
            return None

    def delete_session(self, session_id, user_id):
        """Delete a session"""
        try:
            response = requests.delete(
                f"{self.base_url}/api/v1/sessions/{session_id}",
                headers=self.headers,
                params={"userId": user_id},
                timeout=30
            )
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to delete session: {str(e)}")
            return False

    def add_message(self, session_id, user_id, sender, content, context_metadata=None):
        """Add a message to a session"""
        try:
            message_data = {
                "sender": sender,
                "content": content
            }
            if context_metadata:
                message_data["contextMetadata"] = context_metadata

            response = requests.post(
                f"{self.base_url}/api/v1/sessions/{session_id}/messages",
                headers=self.headers,
                params={"userId": user_id},
                json=message_data,
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to add message: {str(e)}")
            return None

    def get_messages(self, session_id, user_id, skip=0, limit=50):
        """Get messages for a session"""
        try:
            response = requests.get(
                f"{self.base_url}/api/v1/sessions/{session_id}/messages",
                headers=self.headers,
                params={
                    "userId": user_id,
                    "skip": skip,
                    "limit": limit
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to fetch messages: {str(e)}")
            return {"messages": [], "total": 0}

    def chat(self, session_id, user_id, message, temperature=0.7, use_rag=False):
        """Send a chat message to the AI"""
        try:
            chat_data = {
                "message": message,
                "temperature": temperature,
                "useRag": use_rag
            }

            response = requests.post(
                f"{self.base_url}/api/v1/sessions/{session_id}/chat",
                headers=self.headers,
                params={"userId": user_id},
                json=chat_data,
                timeout=60
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Failed to send chat message: {str(e)}")
            return None

# Initialize API client
api_client = ChatAPIClient(API_BASE_URL, API_KEY)

# Streamlit App Configuration
st.set_page_config(
    page_title="RAG Chat Assistant",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main {
        background-color: #f5f5f5;
    }
    .sidebar .sidebar-content {
        background-color: #2c3e50;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .user-message {
        background-color: #e3f2fd;
        border-left: 4px solid #2196f3;
    }
    .assistant-message {
        background-color: #f3e5f5;
        border-left: 4px solid #9c27b0;
    }
    .session-item {
        padding: 0.5rem;
        margin: 0.25rem 0;
        border-radius: 0.25rem;
        cursor: pointer;
        transition: background-color 0.3s;
    }
    .session-item:hover {
        background-color: #34495e;
    }
    .session-item.active {
        background-color: #3498db;
    }
</style>
""", unsafe_allow_html=True)

# Session state initialization
if "current_session" not in st.session_state:
    st.session_state.current_session = None
if "messages" not in st.session_state:
    st.session_state.messages = {}
if "user_id" not in st.session_state:
    st.session_state.user_id = DEFAULT_USER_ID
if "sessions" not in st.session_state:
    st.session_state.sessions = []
if "show_new_chat" not in st.session_state:
    st.session_state.show_new_chat = False

def load_sessions():
    """Load sessions for the current user"""
    sessions = api_client.get_sessions(st.session_state.user_id)
    st.session_state.sessions = sessions or []

def load_messages(session_id):
    """Load messages for a session"""
    if session_id not in st.session_state.messages:
        messages_data = api_client.get_messages(session_id, st.session_state.user_id, 0, 100)
        st.session_state.messages[session_id] = messages_data.get("messages", [])
    return st.session_state.messages[session_id]

def create_new_session(title):
    """Create a new chat session"""
    session = api_client.create_session(st.session_state.user_id, title)
    if session:
        st.session_state.current_session = session
        st.session_state.messages[session["id"]] = []
        load_sessions()
        st.session_state.show_new_chat = False
        st.rerun()

def delete_session(session_id):
    """Delete a session"""
    if api_client.delete_session(session_id, st.session_state.user_id):
        if st.session_state.current_session and st.session_state.current_session["id"] == session_id:
            st.session_state.current_session = None
        if session_id in st.session_state.messages:
            del st.session_state.messages[session_id]
        load_sessions()
        st.rerun()

def send_chat_message(message, use_rag=False):
    """Send a chat message and get response"""
    if not st.session_state.current_session:
        st.error("Please select or create a chat session first.")
        return

    session_id = st.session_state.current_session["id"]

    # Add user message to UI immediately
    user_message = {
        "id": str(uuid.uuid4()),
        "sender": "USER",
        "content": message,
        "createdAt": datetime.now().isoformat()
    }
    st.session_state.messages[session_id].append(user_message)

    # Show loading indicator
    with st.spinner("Thinking..."):
        # Send to backend
        response = api_client.chat(session_id, st.session_state.user_id, message, 0.7, use_rag)

        if response:
            # Add assistant response
            assistant_message = {
                "id": str(uuid.uuid4()),
                "sender": "ASSISTANT",
                "content": response.get("aiResponse", "No response received."),
                "createdAt": datetime.now().isoformat(),
                "contextMetadata": {
                    "sources": response.get("sources", [])
                }
            }
            st.session_state.messages[session_id].append(assistant_message)
        else:
            st.error("Failed to get response from the server.")

# Sidebar
with st.sidebar:
    st.title("💬 RAG Chat")

    # User ID configuration
    st.subheader("User Settings")
    new_user_id = st.text_input("User ID", value=st.session_state.user_id)
    if new_user_id != st.session_state.user_id:
        st.session_state.user_id = new_user_id
        st.session_state.current_session = None
        st.session_state.messages = {}
        load_sessions()

    # New chat button
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.show_new_chat = True

    # New chat dialog
    if st.session_state.show_new_chat:
        with st.form("new_chat_form"):
            chat_title = st.text_input("Chat Title", placeholder="Enter chat title...")
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("Create", use_container_width=True):
                    if chat_title.strip():
                        create_new_session(chat_title.strip())
                    else:
                        st.error("Please enter a chat title")
            with col2:
                if st.form_submit_button("Cancel", use_container_width=True):
                    st.session_state.show_new_chat = False

    st.divider()

    # Sessions list
    st.subheader("Chat Sessions")
    load_sessions()

    if not st.session_state.sessions:
        st.info("No chat sessions yet. Create one to get started!")
    else:
        for session in st.session_state.sessions:
            col1, col2 = st.columns([4, 1])

            with col1:
                is_active = st.session_state.current_session and st.session_state.current_session["id"] == session["id"]
                if st.button(
                    f"{'⭐' if session.get('favorite') else ''} {session['title']}",
                    key=f"btn_{session['id']}",
                    use_container_width=True,
                    type="primary" if is_active else "secondary"
                ):
                    st.session_state.current_session = session
                    st.rerun()

            with col2:
                if st.button("🗑️", key=f"del_{session['id']}", help="Delete session"):
                    delete_session(session["id"])

# Main content area
st.title("RAG Chat Assistant")

# Chat interface
if st.session_state.current_session:
    session = st.session_state.current_session
    st.subheader(session["title"])

    # Chat settings
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        use_rag = st.checkbox("Use RAG (Retrieve documents)", value=False)
    with col2:
        if st.button("🔄 Refresh Messages"):
            if session["id"] in st.session_state.messages:
                del st.session_state.messages[session["id"]]
            st.rerun()
    with col3:
        if st.button("📝 Rename"):
            new_title = st.text_input("New title", value=session["title"], key="rename_input")
            if new_title and new_title != session["title"]:
                updated = api_client.update_session(session["id"], st.session_state.user_id, new_title)
                if updated:
                    st.session_state.current_session = updated
                    load_sessions()
                    st.rerun()

    # Chat messages
    messages_container = st.container()

    with messages_container:
        messages = load_messages(session["id"])

        if not messages:
            st.info("No messages yet. Start a conversation below!")
        else:
            for msg in messages:
                with st.chat_message("user" if msg["sender"] == "USER" else "assistant"):
                    st.write(msg["content"])

                    # Show sources for RAG responses
                    if (msg["sender"] == "ASSISTANT" and
                        msg.get("contextMetadata") and
                        msg["contextMetadata"].get("sources")):

                        with st.expander("📚 View Sources"):
                            for source in msg["contextMetadata"]["sources"]:
                                st.write(f"**File:** {source.get('filename', 'Unknown')}")
                                st.write(f"**Content:** {source.get('content', '')}")
                                st.divider()

    # Chat input
    user_input = st.chat_input("Type your message here...")

    if user_input:
        send_chat_message(user_input, use_rag)
        st.rerun()

else:
    # Welcome screen when no session is selected
    st.markdown("""
    <div style='text-align: center; padding: 4rem;'>
        <h1>🤖 Welcome to RAG Chat Assistant</h1>
        <p style='font-size: 1.2rem; color: #666;'>
            Start a conversation by creating a new chat session or selecting an existing one from the sidebar.
        </p>
        <div style='margin-top: 3rem;'>
            <h3>🚀 Quick Start</h3>
            <div style='display: flex; justify-content: center; gap: 1rem; margin-top: 1rem;'>
                <div style='padding: 1rem; background: white; border-radius: 0.5rem; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                    <h4>💬 Regular Chat</h4>
                    <p>Chat with the AI assistant without document context</p>
                </div>
                <div style='padding: 1rem; background: white; border-radius: 0.5rem; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                    <h4>📚 RAG Chat</h4>
                    <p>Enable RAG to chat with your documents</p>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888;'>"
    "RAG Chat Assistant • Powered by Spring Boot & Streamlit"
    "</div>",
    unsafe_allow_html=True
)