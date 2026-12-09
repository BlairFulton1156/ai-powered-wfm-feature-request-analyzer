import streamlit as st
import streamlit.components.v1 as components
from pathlib import Path

st.title("Geolocation Integration Test")
st.write("Clicking the button shares your IP with IPinfo and returns approximate location and network information to this application.")

geo = components.declare_component(
    "geo_lookup",
    path=str(Path(__file__).parent / "geo_component")
)

result = geo(key="geo_test", default=None)

if result:
    st.success("Python successfully received the geographic information.")
    st.json(result)
