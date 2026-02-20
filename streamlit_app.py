import streamlit as st
from rac import RAGSystem
import os
import json
import uuid
from datetime import datetime
import base64

st.set_page_config(page_title="TK's RAG Chatbot", page_icon="logo/tk_Primary_Logo_RGB_white_600dpi.png", layout="wide")

HISTORY_FILE = "chat_history.json"

def load_chats():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_chats(chats):
    with open(HISTORY_FILE, "w") as f:
        json.dump(chats, f, indent=4)

st.markdown("""
<style>
    .stApp { background-color: #212121; color: #ececec; }
    
    .welcome-container {
        display: flex; flex-direction: column; align-items: center; justify-content: center;
        height: 50vh; text-align: center;
    }
    .welcome-title { font-size: 2.2rem; font-weight: 600; color: #ffffff; margin-bottom: 2rem; }

    section[data-testid="stSidebar"] { 
        background-color: #171717 !important; 
        border-right: 1px solid #343541;
    }
    section[data-testid="stSidebar"] .stButton > button {
        border-radius: 8px !important;
        text-align: left !important;
        justify-content: flex-start !important;
        padding: 8px 12px !important;
        background-color: transparent !important;
        border: 1px solid transparent !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #2f2f2f !important;
    }
    
    [data-testid="stSidebar"] button[key="global_new_chat"] {
        border: 1px solid #4d4d4d !important;
        background-color: #343541 !important;
    }
    
    [data-testid="stChatMessage"] {
        background-color: transparent !important;
        padding: 1.5rem 1rem !important;
        border-radius: 0 !important;
    }
    
    div[data-testid="stChatMessageAvatarUser"] {
        background-color: #3b82f6 !important;
        color: white !important;
    }
    div[data-testid="stChatMessageAvatarAssistant"] {
        background-color: #2563eb !important;
        color: white !important;
    }
    
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageContent"]):nth-child(even) {
        display: flex;
        flex-direction: row-reverse;
    }
    
    [data-testid="stChatMessageContent"] {
        max-width: 80%;
        padding: 0.8rem 1.2rem !important;
        border-radius: 1.2rem !important;
        line-height: 1.6;
    }

    [data-testid="stChatMessage"][data-testid="stChatMessage-user"] [data-testid="stChatMessageContent"] {
        background-color: #343541 !important;
        margin-left: auto;
    }
    
    [data-testid="stChatMessage"][data-testid="stChatMessage-assistant"] [data-testid="stChatMessageContent"] {
        background-color: transparent !important;
    }

    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: #424242; border-radius: 10px; }
    ::-webkit-scrollbar-thumb:hover { background: #565869; }

    #MainMenu {visibility: hidden;} footer {visibility: hidden;}
    
    .stChatInputContainer {
        padding: 2.5rem 1.5rem 1.5rem !important;
        background: linear-gradient(180deg, rgba(33,33,33,0) 0%, rgba(33,33,33,1) 50%) !important;
    }
</style>
""", unsafe_allow_html=True)

if "rag" not in st.session_state:
    docs_dir = r"C:\tkmits_document"
    if os.path.exists(docs_dir):
        pdf_files = [os.path.join(docs_dir, f) for f in os.listdir(docs_dir) if f.endswith('.pdf')]
    else:
        pdf_files = []
        st.warning(f"Directory {docs_dir} not found. Please ensure it exists.")
        
    with st.spinner("Initializing RAG System..."):
        st.session_state.rag = RAGSystem(pdf_files=pdf_files)
        st.session_state.rag.initialize()

if "conversations" not in st.session_state:
    st.session_state.conversations = load_chats()

if "current_chat_id" not in st.session_state:
    if st.session_state.conversations:
        st.session_state.current_chat_id = list(st.session_state.conversations.keys())[0]
    else:
        new_id = str(uuid.uuid4())
        st.session_state.conversations[new_id] = {"title": "New Chat", "messages": [], "updated_at": datetime.now().isoformat()}
        st.session_state.current_chat_id = new_id

with st.sidebar:
    try:
        with open("logo/tk_Primary_Logo_RGB_white_600dpi.png", "rb") as f:
            logo_b64 = base64.b64encode(f.read()).decode()
        st.markdown(f"""
            <div style='display: flex; align-items: center; gap: 15px; padding: 10px; margin-bottom: 20px; 
                        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%); border-radius: 12px;
                        box-shadow: 0 4px 6px rgba(0,0,0,0.3);'>
                <img src='data:image/png;base64,{logo_b64}' style='width: 50px; height: auto;'>
                <div style='color: #ffffff; font-weight: 700; font-size: 1.1rem; letter-spacing: 0.5px; line-height: 1.2;'>
                    TK'S RAG<br>CHATBOT
                </div>
            </div>
        """, unsafe_allow_html=True)
    except Exception:
        st.markdown("<h3 style='color: #3b82f6;'>TK'S RAG CHATBOT</h3>", unsafe_allow_html=True)

    if st.button("＋ New chat", use_container_width=True, help="Start a fresh conversation", key="global_new_chat"):
        new_id = str(uuid.uuid4())
        st.session_state.conversations[new_id] = {"title": "New Chat", "messages": [], "updated_at": datetime.now().isoformat()}
        st.session_state.current_chat_id = new_id
        st.rerun()
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if "edit_id" in st.session_state:
        cid = st.session_state.edit_id
        if cid in st.session_state.conversations:
            new_title = st.text_input("New Title:", value=st.session_state.conversations[cid]["title"], key="rename_input")
            c1, c2 = st.columns(2)
            with c1:
                if st.button("Done", use_container_width=True):
                    st.session_state.conversations[cid]["title"] = new_title
                    save_chats(st.session_state.conversations)
                    del st.session_state.edit_id
                    st.rerun()
            with c2:
                if st.button("X", use_container_width=True):
                    del st.session_state.edit_id
                    st.rerun()

    st.markdown("---")
    
    now = datetime.now()
    all_chats = st.session_state.conversations
    
    today_chats = []
    previous_chats = []
    
    for cid, info in all_chats.items():
        updated_at = datetime.fromisoformat(info.get("updated_at", now.isoformat()))
        if updated_at.date() == now.date():
            today_chats.append((cid, info))
        else:
            previous_chats.append((cid, info))
            
    today_chats.sort(key=lambda x: x[1].get("updated_at", ""), reverse=True)
    previous_chats.sort(key=lambda x: x[1].get("updated_at", ""), reverse=True)
    
    def render_chat_list(chat_tuple_list, label):
        if chat_tuple_list:
            st.markdown(f"<div style='color: #8e8e8e; font-size: 0.75rem; margin-top: 1rem; margin-bottom: 0.5rem; font-weight: 600; padding-left: 0.5rem;'>{label}</div>", unsafe_allow_html=True)
            for cid, info in chat_tuple_list:
                is_active = cid == st.session_state.current_chat_id
                btn_label = f" {info['title']}"
                if is_active:
                    btn_label = f" {info['title']}"
                
                if st.button(btn_label, key=f"list_{cid}", use_container_width=True):
                    st.session_state.current_chat_id = cid
                    st.rerun()

    render_chat_list(today_chats, "Today")
    render_chat_list(previous_chats, "Previous")

    st.markdown("<div style='flex-grow: 1; height: 100px;'></div>", unsafe_allow_html=True)
    st.markdown("---")
    if st.button(" Clear all conversations", use_container_width=True):
        st.session_state.conversations = {}
        if os.path.exists(HISTORY_FILE): os.remove(HISTORY_FILE)
        st.session_state.current_chat_id = None
        st.rerun()

if st.session_state.current_chat_id:
    current_chat = st.session_state.conversations[st.session_state.current_chat_id]
else:
    st.info("Start a new chat to get started!")
    st.stop()

if not current_chat["messages"]:
    st.markdown('''
        <div class="welcome-container">
            <h1 class="welcome-title" style="font-size: 2.5rem; letter-spacing: -0.02em;">How can I help?</h1>
        </div>
    ''', unsafe_allow_html=True)

for message in current_chat["messages"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask me anything..."):
    new_message = {"role": "user", "content": prompt}
    current_chat["messages"].append(new_message)
    
    if current_chat["title"] == "New Chat" or len(current_chat["messages"]) <= 2:
        current_chat["title"] = prompt[:30] + ("..." if len(prompt) > 30 else "")
    
    current_chat["updated_at"] = datetime.now().isoformat()
    save_chats(st.session_state.conversations)
    st.rerun()

if current_chat["messages"] and current_chat["messages"][-1]["role"] == "user":
    last_prompt = current_chat["messages"][-1]["content"]
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                retrieved = st.session_state.rag.retrieve_chunks(last_prompt)
                response = st.session_state.rag.ask_llm(last_prompt, retrieved)
                st.markdown(response)
                
                if retrieved:
                    with st.expander("🔍 Sources"):
                        for i, chunk in enumerate(retrieved):
                            st.info(f"**{chunk['file'].split(os.sep)[-1]} (Page {chunk['page']})**\n\n{chunk['content'][:300]}...")
            except Exception as e:
                st.error(f"Error: {str(e)}")
                response = "I encountered an error while searching your documents."
            
            current_chat["messages"].append({"role": "assistant", "content": response})
            current_chat["updated_at"] = datetime.now().isoformat()
            save_chats(st.session_state.conversations)
            st.rerun()
