from azure.core.credentials import AzureKeyCredential
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.ai.documentintelligence.models import AnalyzeDocumentRequest
from utils.Config import Config

def analyze_credit_card(card_url):
    
    credential = AzureKeyCredential(Config.SUBSCRIPTION_KEY)
    document_client = DocumentIntelligenceClient(endpoint=Config.ENDPOINT, credential=credential)

    # A versão instalada exige o parâmetro body em begin_analyze_document
    card_info = document_client.begin_analyze_document(
        "prebuilt-creditCard",
        AnalyzeDocumentRequest(url_source=card_url)
    )
    result = card_info.result()

    if not result.documents:
        return None

    document = result.documents[0]
    fields = document.fields or {}

    def _get_field_text(name):
        field = fields.get(name)
        if not field:
            return ""

        if getattr(field, "value_string", None):
            return field.value_string

        if getattr(field, "value_date", None):
            return str(field.value_date)

        return getattr(field, "content", "") or ""

    def _get_first_field_text(field_names):
        for field_name in field_names:
            value = _get_field_text(field_name)
            if value:
                return value
        return ""

    return {
        "card_name": _get_first_field_text(["CardType", "Network", "Brand"]),
        "cardholder_name": _get_first_field_text(["CardholderName", "NameOnCard"]),
        "issuer_bank": _get_first_field_text(["IssuerBank", "BankName"]),
        "expiration_date": _get_first_field_text(["ExpirationDate", "ExpiryDate", "ValidThru"]),
        "detected_fields": list(fields.keys())
    }

    return None
