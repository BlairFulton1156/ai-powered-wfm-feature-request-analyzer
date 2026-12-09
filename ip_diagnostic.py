import streamlit as st
import streamlit.components.v1 as components

st.title("Browser Geolocation Diagnostic")
st.write("This test sends your public IP to IPinfo only when you click the button.")

components.html("""
<button onclick="lookup()" style="padding:12px;cursor:pointer">
    Test Geolocation
</button>
<pre id="result"></pre>
<script>
async function lookup() {
    const result = document.getElementById("result");
    result.textContent = "Testing...";
    try {
        const response = await fetch("https://ipinfo.io/json");
        if (!response.ok) throw new Error(response.status);
        const data = await response.json();
        result.textContent = JSON.stringify({
            Country: data.country,
            City: data.city,
            Network: data.org
        }, null, 2);
    } catch (error) {
        result.textContent = "Lookup failed: " + error.message;
    }
}
</script>
""", height=250)
