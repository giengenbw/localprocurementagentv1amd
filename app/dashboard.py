import streamlit as st
from agents.procurement_agent import ProcurementAgent
st.set_page_config(page_title='Local Procurement AI Agent',layout='wide');st.title('本地采购 AI 助手')
st.warning('演示版：SAP 真实保存和邮件自动发送均被禁用。')
text=st.text_area('输入采购指令',placeholder='Erstelle eine Bestellung für Material 123456, 10 Stück, Liefertermin 15.12.2026.')
use=st.toggle('使用本地小模型',True)
if st.button('分析',type='primary') and text:st.json(ProcurementAgent().handle(text,use).model_dump(mode='json'))
