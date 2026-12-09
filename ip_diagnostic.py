import ipaddress
import streamlit as st

st.set_page_config(page_title='Connection Diagnostic')
st.title('Streamlit Connection Diagnostic')
st.caption('Tests address availability without displaying or storing IP addresses. Header values are not necessarily trustworthy.')

def classify(value):
    if not value:
        return 'Not supplied'
    try:
        address = ipaddress.ip_address(value.strip())
        if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped:
            address = address.ipv4_mapped
        if address.is_loopback:
            return 'Loopback address'
        return 'Public address candidate' if address.is_global else 'Non-public address'
    except (ValueError, TypeError):
        return 'Unrecognized address format'

rows = [{'Source': 'st.context.ip_address', 'Result': classify(st.context.ip_address)}]
for name in ('X-Forwarded-For', 'X-Real-IP', 'CF-Connecting-IP', 'True-Client-IP', 'X-Client-IP'):
    value = st.context.headers.get(name, '')
    results = [classify(part) for part in value.split(',')]
    rows.append({'Source': name, 'Result': ' / '.join(results)})
st.table(rows)
st.info('A public address candidate is not proof of the visitor address. Proxy header provenance must be verified before use.')
