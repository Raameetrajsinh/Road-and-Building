import streamlit as st
import requests
 
# ================= CONFIG =================
 
API_BASE = "https://moveably-unsurprising-trudy.ngrok-free.dev"
 
st.set_page_config(
    page_title="R&B Chat Agent",
    page_icon="📄",
    layout="centered"
)
 
# ================= SESSION STATE =================
 
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
 
if "username" not in st.session_state:
    st.session_state.username = None
 
if "role" not in st.session_state:
    st.session_state.role = None
 
if "messages" not in st.session_state:
    st.session_state.messages = []
 
# ================= SIDEBAR =================
 
st.sidebar.title("🔐 Authentication")
 
if st.session_state.logged_in:
    st.sidebar.success(
        f"Logged in as {st.session_state.username} ({st.session_state.role})"
    )
 
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = None
        st.session_state.role = None
        st.session_state.messages = []
        st.rerun()
 
# ================= LOGIN / SIGNUP =================
 
if not st.session_state.logged_in:
 
    tab1, tab2 = st.tabs(["Login", "Signup"])
 
    # ---------- LOGIN ----------
    with tab1:
        st.subheader("Login")
 
        username = st.text_input("Username", key="login_user")
        password = st.text_input("Password", type="password", key="login_pass")
 
        if st.button("Login"):
            res = requests.post(
                f"{API_BASE}/login",
                json={"username": username, "password": password}
            )
 
            if res.status_code == 200:
                data = res.json()
                st.session_state.logged_in = True
                st.session_state.username = data["username"]
                st.session_state.role = data["role"]
                st.success("Login successful")
                st.rerun()
            else:
                st.error("Invalid credentials")
 
    # ---------- SIGNUP ----------
    with tab2:
        st.subheader("Signup")
 
        su_user = st.text_input("Username", key="signup_user")
        su_pass = st.text_input("Password", type="password", key="signup_pass")
 
        if st.button("Signup"):
            res = requests.post(
                f"{API_BASE}/signup",
                json={"username": su_user, "password": su_pass}
            )
 
            if res.status_code == 200:
                st.success("Signup successful. Please login.")
            else:
                st.error(res.json().get("detail", "Signup failed"))
 
    st.stop()
 
# ================= CHAT UI =================
 
st.title("R&B Chat Agent")
 
# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            with st.expander("📌 Sources"):
                for s in msg["sources"]:
                    st.markdown(f"- {s}")
 
# User input
user_query = st.chat_input("Ask a question about the tender...")
 
if user_query:
 
    # Show user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_query
    })
 
    with st.chat_message("user"):
        st.markdown(user_query)
 
    # Call API
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            headers = {
                "X-ROLE": st.session_state.role,
                "X-USER": st.session_state.username
            }
 
            res = requests.post(
                f"{API_BASE}/chat",
                json={"question": user_query},
                headers=headers,
                timeout=120
            )
 
            if res.status_code == 200:
                data = res.json()
                answer = data["answer"]
                sources = data["sources"]
 
                st.markdown(answer)
 
                # if sources:
                #     with st.expander("📌 Sources"):
                #         for s in sources:
                #             st.markdown(f"- {s}")
 
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })
            else:
                st.error("Failed to get response from API")
 
# ================= ADMIN CHAT HISTORY =================
 
if st.session_state.role == "admin":
    st.divider()
    st.subheader("🛡 Admin: View User Chat History")
 
    target_user = st.text_input("Enter username")
 
    if st.button("Fetch Chat History"):
        res = requests.get(
            f"{API_BASE}/chat/history",
            params={
                "role": "admin",
                "username": target_user
            }
        )
 
        if res.status_code == 200:
            chats = res.json()
 
            if not chats:
                st.info("No chat history found")
            else:
                for chat in chats:
                    st.markdown(f"**Q:** {chat['question']}")
                    st.markdown(f"**A:** {chat['answer']}")
                    if chat.get("sources"):
                        st.markdown("**Sources:**")
                        for s in chat["sources"]:
                            st.markdown(f"- {s}")
                    st.markdown("---")
        else:
            st.error("Failed to fetch chat history")
