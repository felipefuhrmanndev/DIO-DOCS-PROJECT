import streamlit as st
from services.blob_service import upload_to_blob
from services.credit_card_service import analyze_credit_card

def configure_interface():
    st.title("Uploads de Arquivos DIO - Desafio 1 - Azure - Fake documents")
    uploaded_file = st.file_uploader("Escolha um arquivo para upload", type=["png", "jpg", "jpeg", "pdf"])

    if uploaded_file is not None:
        fileName = uploaded_file.name
        # Enviar para o Azure Blob Storage
        blob_url = upload_to_blob(uploaded_file, fileName)  
        if blob_url:
            st.write(f"Arquivo '{fileName}' enviado com sucesso! URL: {blob_url}")
            credit_card_info = analyze_credit_card(blob_url)
            show_image_and_validation(blob_url, credit_card_info)

        else:
            st.error(f"Erro ao enviar o arquivo '{fileName}'. Tente novamente.")

def show_image_and_validation(blob_url, credit_card_info):
    st.image(blob_url, caption="Documento Enviado", use_column_width=True)
    st.write("Resultado da Análise:")

    has_extracted_data = bool(credit_card_info and any([
        credit_card_info.get("card_name"),
        credit_card_info.get("cardholder_name"),
        credit_card_info.get("issuer_bank"),
        credit_card_info.get("expiration_date")
    ]))

    if has_extracted_data:
        card_title = credit_card_info.get("card_name") or "Cartão detectado"
        st.markdown(f"<h1 style='color: green;'>Cartão Válido: {card_title}</h1>", unsafe_allow_html=True)
        st.write(f"Nome do Titular: {credit_card_info['cardholder_name']}")
        st.write(f"Banco Emissor: {credit_card_info['issuer_bank']}")
        st.write(f"Data de Validade: {credit_card_info['expiration_date']}")
    else:
        st.markdown("<h1 style='color: red;'>Cartão Inválido</h1>", unsafe_allow_html=True)
        st.write("O documento enviado não é um cartão de crédito válido ou as informações não puderam ser extraídas.")
        if credit_card_info and credit_card_info.get("detected_fields"):
            st.caption(f"Campos detectados pela API: {', '.join(credit_card_info['detected_fields'])}")

if __name__ == "__main__":
    configure_interface()