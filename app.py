import streamlit as st
from rag_pipeline import generate_itinerary  

# Page config
st.set_page_config(
    page_title="Travel Itinerary Generator",
    page_icon="✈️",
    layout="wide"
)


# Sidebar
with st.sidebar:
    st.header("Settings")
    st.info("Currently using Groq + free local embeddings")
    
    temperature = st.slider(
        "Creativity (temperature)",
        min_value=0.0,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Higher = more creative, lower = more factual"
    )
    
    # Future: we'll pass temperature to the LLM if you modify rag_pipeline.py
    # For now it's just visual


# Main content

st.title("Travel Itinerary Generator")
st.caption("Describe your dream trip and get a personalized plan")

# Input
query = st.text_input(
    "Describe your trip",
    placeholder="Example: 5-day family trip to Tokyo on a medium budget",
    value=st.session_state.get("last_query", "")
)

col1, col2 = st.columns([4, 1])
with col1:
    generate_btn = st.button("Generate Itinerary", type="primary", use_container_width=True)

with col2:
    clear_btn = st.button("Clear", use_container_width=True)

# Photo upload (placeholder – multimodal coming soon)
with st.expander("Upload a photo for inspiration (optional)"):
    uploaded_file = st.file_uploader(
        "Upload image (jpg/png)",
        type=["jpg", "jpeg", "png"],
        help="We'll describe the image and use it to personalize the trip (feature coming soon)"
    )
    if uploaded_file:
        st.info("Image upload support is prepared — multimodal description will be added next.")


# Generation logic
if clear_btn:
    st.session_state.pop("last_query", None)
    st.rerun()

if generate_btn or (st.session_state.get("last_query") and query == st.session_state["last_query"]):
    if query.strip():
        # Save query for next session
        st.session_state["last_query"] = query
        
        with st.spinner("Creating your personalized itinerary..."):
            try:
                # Optional: you can pass temperature if you modify generate_itinerary()
                itinerary = generate_itinerary(query)
                
                # Show result
                st.success("Itinerary ready!")
                st.markdown(itinerary)
                
                # Download button
                st.download_button(
                    label="Download as Markdown",
                    data=itinerary,
                    file_name="travel_itinerary.md",
                    mime="text/markdown"
                )
                
            except Exception as e:
                st.error(f"Something went wrong during generation: {str(e)}")
                st.info("Check your console for details or try a simpler query.")
    else:
        st.warning("Please describe your trip first.")

# Footer
st.markdown("---")
st.caption("ALL GOOD TRAVEL 2026 |")