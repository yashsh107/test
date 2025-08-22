import os
import time
import base64
import jwt
import requests
from cryptography.hazmat.primitives import serialization
from django.conf import settings
from contract_management.models import *



def get_consent_url():
    """Generate consent URL for DocuSign JWT integration"""
    return (f"https://{settings.DOCUSIGN_AUTH_SERVER}/oauth/auth"
            f"?response_type=code"
            f"&scope=signature%20impersonation"
            f"&client_id={settings.DOCUSIGN_CLIENT_ID}"
            f"&redirect_uri={settings.DOCUSIGN_REDIRECT_URI}")

TOKEN_CACHE = {"access_token": None, "expires_at": 0}

def get_token():
    # Use cached token if valid
    if TOKEN_CACHE["access_token"] and TOKEN_CACHE["expires_at"] > time.time():
        return TOKEN_CACHE["access_token"]

    # Load private key
    with open(settings.DOCUSIGN_PRIVATE_KEY_PATH, "rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(), password=None
        )

    now = int(time.time())
    payload = {
        "iss": settings.DOCUSIGN_CLIENT_ID,
        "sub": settings.DOCUSIGN_USER_ID,
        "aud": settings.DOCUSIGN_AUTH_SERVER,
        "iat": now,
        "exp": now + 3600,
        "scope": "signature impersonation"
    }

    jwt_token = jwt.encode(payload, private_key, algorithm="RS256")
    data = {
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
        "assertion": jwt_token
    }

    try:
        response = requests.post(f"https://{settings.DOCUSIGN_AUTH_SERVER}/oauth/token", data=data)
        response.raise_for_status()  # Raise an error if the status is not 200 OK
    except requests.exceptions.HTTPError as err:
        if "consent_required" in response.text:
            print("yashhhhhh")
            consent_url = get_consent_url()
            print(f"DocuSign consent required! Please have an admin visit: {consent_url}")
            print("After consent is granted, try this function again.")
        print(f"HTTPError: {err}")
        print(f"Response content: {response.text}")  # Print the response body for debugging
        raise

    token = response.json()["access_token"]
    TOKEN_CACHE["access_token"] = token
    TOKEN_CACHE["expires_at"] = now + 3500  # refresh a little before expiration
    return token

def send_envelope(document_url, contract_type, email, name):
    
    # current_dir = os.path.dirname(os.path.abspath(__file__))
    # pdf_path = os.path.join(current_dir, "testing5.pdf")

    # pdf_path = contract.generated_document.path
    
    # pdf_path = document

    # with open(pdf_path, "rb") as f:
    #     pdf_b64 = base64.b64encode(f.read()).decode()

    # document_url = "https://arang-staging.s3.amazonaws.com/media/variant/images/New_testing_document.pdf"
    
    # Download the file 
    response = requests.get(document_url)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch document. Status code: {response.status_code}")

    # Step 2: Convert the file content to Base64
    pdf_b64 = base64.b64encode(response.content).decode()
    

    token = get_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    if contract_type == keys.NEW_RENEWAL_CONTRACT :
        subject = "CMA Contract For Execution"
        message = "Dear Board,\n\nThank you for entrusting CMA to manage your association. As a follow-up to your discussion with your manager, an updated CMA contract is attached for your review and signature. We kindly request that you return the signed contract within 5 business days. Completing this process will ensure we are aligned regarding expectations for the year ahead.\n\nIf you have any questions, please contact your manager or division manager. We appreciate your partnership and thank you for being a valued client of Community Management Associates.\n\n\n Sincerely,\nCommunity Management Associates, Inc."
    else :
        subject = "CMA Addendum For Execution"
        message = "Dear Board,\n\nThank you for entrusting CMA to manage your association. As a follow-up to your discussion with your manager, an updated CMA addendum is attached for your review and signature. We kindly request that you return the signed addendum within 5 business days. Completing this process will ensure we are aligned regarding expectations for the year ahead.\n\nIf you have any questions, please contact your manager or division manager. We appreciate your partnership and thank you for being a valued client of Community Management Associates.\n\n\n Sincerely,\nCommunity Management Associates, Inc."

    payload = {
        "emailSubject": subject,
        "emailBlurb": message,
        "status": "sent",
        "documents": [{
            "documentBase64": pdf_b64,
            "name": "Contract",
            "fileExtension": "pdf",
            "documentId": "1"
        }],
        "recipients": {
            "signers": [{
                "email": email,
                "name": name,
                "recipientId": "1",
                "routingOrder": "1",
                "tabs": {
                    "signHereTabs": [{
                        "anchorString": "By:",
                        "anchorUnits": "pixels",
                        "anchorYOffset": "0",
                        "anchorXOffset": "25",
                        "removeAnchorString": "true",
                        "width": "200",
                        "height": "50"
                    }],
                    "dateSignedTabs": [{
                        "anchorString": "Date:",
                        "anchorUnits": "pixels", 
                        "anchorYOffset": "-3",
                        "anchorXOffset": "35",
                        "removeAnchorString": "true",
                        "width": "120",       
                        "height": "25",
                        "fontSize": "size12",
                        # "anchorIgnoreIfNotPresent": "false",
                        # "anchorCaseSensitive": "false"
                    }],
                    "fullNameTabs": [{
                        "anchorString": "Print Name:",
                        "anchorUnits": "pixels",
                        "anchorYOffset": "-3", 
                        "anchorXOffset": "85",
                        "removeAnchorString": "true",
                        "width": "300",
                        "height": "25",
                        "fontSize": "size12",
                        # "anchorIgnoreIfNotPresent": "false",
                        # "anchorCaseSensitive": "false"
                    }]
                    # "signHereTabs": [{
                    # "xPosition": "100",
                    # "yPosition": "100",
                    # "documentId": "1",
                    # "pageNumber": "1"
                    # }]
                }
            }]
        }
    }

    url = f"{settings.DOCUSIGN_BASE_URI}/v2.1/accounts/{settings.DOCUSIGN_ACCOUNT_ID}/envelopes"
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        print(response.json()["envelopeId"])
        return response.json()["envelopeId"]
    except requests.exceptions.HTTPError as err:
        print(f"HTTPError: {err}")
        print(f"Response content: {response.text}")  # This will show the actual error details
        raise


def download_signed_document(signed_document_url):
    """
    Downloads the signed document from DocuSign using the provided URL.
    """
    headers = {
        "Authorization": f"Bearer {get_token()}"
    }

    response = requests.get(signed_document_url, headers=headers)

    if response :
        return response.content  
    else:
        raise Exception(f"Failed to download signed document: {response}")



def fetch_signed_document_from_docusign(envelope_id):
    """
    Fetches the signed document from DocuSign using the envelope ID.
    """
    
    url = f"{settings.DOCUSIGN_BASE_URI}/v2.1/accounts/{settings.DOCUSIGN_ACCOUNT_ID}/envelopes/{envelope_id}/documents/"
    headers = {
        "Authorization": f"Bearer {get_token()}"
    }

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        documents = response.json()
        uri = documents.get('envelopeDocuments')[0].get("uri")
        signed_document_url = f"{settings.DOCUSIGN_BASE_URI}/v2.1/accounts/{settings.DOCUSIGN_ACCOUNT_ID}{uri}"
        return signed_document_url
    else:
        print(f"Failed to fetch documents for envelope {envelope_id}: {response.status_code}")
        return None
    
