import streamlit as st
from ollama_chat import ask_ollama

st.set_page_config(page_title="CampaignGPT", layout="centered")
st.title("CampaignGPT — Business Campaign Chatbot")

if "history" not in st.session_state:
    st.session_state.history = []


def display_message(role, text):
    if role == "user":
        st.markdown(f"**You:** {text}")
    else:
        st.markdown(f"**Assistant:**\n\n{text}")


def build_user_message(details: dict) -> str:
    parts = []
    if details.get("business_name"):
        parts.append(f"Business name: {details['business_name'].strip()}")
    if details.get("product_desc"):
        parts.append(f"Product/Service description: {details['product_desc'].strip()}")
    if details.get("audience"):
        parts.append(f"Target audience: {details['audience'].strip()}")
    if details.get("tone"):
        parts.append(f"Tone: {details['tone']}")
    if details.get("extras"):
        parts.append(f"Additional details: {details['extras'].strip()}")

    return (
        "Please generate a marketing campaign following the required structure in the system prompt. "
        "Make it business-ready and tailored to the provided information.\n\n"
        + "\n".join(parts)
    )


with st.form("campaign_form"):
    business_name = st.text_input("Business name (optional)")
    product_desc = st.text_area("Product / Service description (optional)")
    audience = st.text_input("Target audience (optional)")
    tone = st.selectbox("Tone", ["Professional", "Casual", "Playful", "Bold", "Minimal"], index=0)
    extras = st.text_area("Additional details / constraints (optional)")
    submitted = st.form_submit_button("Generate Campaign")

if submitted:
    # If both business name and product are missing, ask exactly one follow-up question
    if not business_name.strip() and not product_desc.strip():
        # Show exactly one concise follow-up input to the user (ask for product/service description)
        st.warning("Please answer exactly one follow-up question to continue.")
        followup = st.text_input(
            "In one sentence, what is your product or service? (Provide either this or a business name.)"
        )
        if st.button("Submit info") and followup.strip():
            # Use the followup as product description and continue
            details = {
                "business_name": business_name,
                "product_desc": followup,
                "audience": audience,
                "tone": tone,
                "extras": extras,
            }
            user_message = build_user_message(details)
            st.session_state.history.append(("user", user_message))
            with st.spinner("Generating campaign — contacting Ollama..."):
                reply = ask_ollama(user_message)
            if reply.startswith("[Error]") or reply.startswith("[Ollama error]"):
                st.error(reply)
                st.markdown("Check the `ollama_error.log` file in the project folder for details.")
            st.session_state.history.append(("assistant", reply))
    else:
        details = {
            "business_name": business_name,
            "product_desc": product_desc,
            "audience": audience,
            "tone": tone,
            "extras": extras,
        }
        user_message = build_user_message(details)
        st.session_state.history.append(("user", user_message))
        with st.spinner("Generating campaign — contacting Ollama..."):
            reply = ask_ollama(user_message)
        if reply.startswith("[Error]") or reply.startswith("[Ollama error]"):
            st.error(reply)
            st.markdown("Check the `ollama_error.log` file in the project folder for details.")
        st.session_state.history.append(("assistant", reply))


st.write("---")
for role, content in st.session_state.history:
    display_message(role, content)
