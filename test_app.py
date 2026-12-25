from streamlit.testing.v1 import AppTest
app=AppTest.from_file('app.py',default_timeout=30).run()
assert not app.exception
print(ascii([m.value for m in app.metric]))
assert app.metric[0].value=='29,343'
app.selectbox[0].select('Hyderabad').run()
assert app.metric[3].value=='₹-52.14'
app.selectbox[2].select(2).run()
app.selectbox[3].select('control').run()
app.selectbox[4].select('SHYD01').run()
assert not app.exception
print(ascii([m.value for m in app.metric]))
