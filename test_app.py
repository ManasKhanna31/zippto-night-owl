from streamlit.testing.v1 import AppTest
app=AppTest.from_file('app.py',default_timeout=30).run()
assert not app.exception
print(ascii([m.value for m in app.metric]))
assert app.metric[0].value=='29,343'
app.selectbox[0].select('Hyderabad').run()
assert app.metric[3].value=='−₹52.14'
app.selectbox[2].select(2).run()
app.selectbox[3].select('control').run()
app.selectbox[4].select('SHYD01').run()
assert not app.exception
print(ascii([m.value for m in app.metric]))

assert app.metric[0].value=='76'
assert len(app.expander)==12
app.selectbox[5].select('Bengaluru').run()
app.slider[0].set_value(100).run()
assert app.metric[-1].value=='−₹75,430.20'
app.text_input[0].set_value('Mumbai night free vs control by week')
app.button[0].click().run()
assert len(app.dataframe[0].value)==16
assert not app.exception
