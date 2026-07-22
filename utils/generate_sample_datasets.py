"""AEGIS Sentinel - Sample Datasets Generator

Generates realistic sample CSV/TXT files adhering strictly to the exact schemas
of all 11 supported public datasets for demonstration, validation, and testing.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "sample_data" / "datasets"


def generate_samples() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    (BASE_DIR.parent / "etl" / "imports").mkdir(parents=True, exist_ok=True)
    (BASE_DIR.parent / "etl" / "exports").mkdir(parents=True, exist_ok=True)

    # 1. SMS Spam
    sms_path = BASE_DIR / "sms_spam.csv"
    sms_path.write_text(
        "v1,v2\n"
        "ham,Go until jurong point crazy.. Available only in bugis n great world la e buffet...\n"
        "spam,URGENT! You have won a 1 week FREE membership in our £100 000 Prize Jackpot! TXT CLAIM to 81010\n"
        "ham,Ok lar... Joking wif u oni...\n"
        "spam,Free entry in 2 a wkly comp to win FA Cup final tkts 21st May 2005. Text FA to 87121 to receive entry question\n"
        "ham,U dun say so early hor... U c already then say...\n"
        "spam,WINNER!! As a valued network customer you have been selected to receive a £900 prize reward! Call 09061701461\n",
        encoding="utf-8"
    )

    # 2. Nazario Phishing
    naz_path = BASE_DIR / "nazario_phishing.csv"
    naz_path.write_text(
        "subject,sender,recipient,body\n"
        "Urgent Account Verification Required,security@alert-bank.com,target@corp.com,\"Dear Customer, your bank account has been flagged for suspicious activity. Click http://phish-bank.com/login to verify your security credentials immediately or your account will be suspended.\"\n"
        "Update Your PayPal Password,support@paypal-security.org,user@mail.com,\"We detected an unauthorized login to your PayPal account from IP 192.168.1.1. Reset password now at http://paypal-verify-auth.org/reset.\"\n",
        encoding="utf-8"
    )

    # 3. Phishing Websites
    phish_web = BASE_DIR / "phishing_websites.csv"
    phish_web.write_text(
        "having_IP_Address,URL_Length,having_At_Symbol,SSLfinal_State,having_Sub_Domain,Result\n"
        "-1,1,-1,1,-1,-1\n"
        "1,1,1,-1,0,1\n"
        "1,0,1,-1,-1,1\n"
        "-1,0,-1,1,0,-1\n",
        encoding="utf-8"
    )

    # 4. IEEE Fraud
    ieee = BASE_DIR / "ieee_fraud.csv"
    ieee.write_text(
        "TransactionID,isFraud,TransactionAmt,TransactionDT,ProductCD\n"
        "2987000,0,68.5,86400,W\n"
        "2987001,0,29.0,86401,W\n"
        "2987002,1,534.0,86402,C\n"
        "2987003,0,50.0,86403,W\n"
        "2987004,1,1200.0,86404,H\n",
        encoding="utf-8"
    )

    # 5. Credit Card Fraud
    cc = BASE_DIR / "creditcard_fraud.csv"
    cc.write_text(
        "Time,Amount,Class,V1,V2,V3\n"
        "0.0,149.62,0,-1.359807,0.072781,2.536347\n"
        "0.0,2.69,0,1.191857,0.266151,0.166480\n"
        "1.0,378.66,1,-1.358354,-1.340163,1.773209\n"
        "2.0,123.50,0,-0.436986,1.200123,0.540112\n",
        encoding="utf-8"
    )

    # 6. Elliptic Bitcoin
    ell_node = BASE_DIR / "elliptic_bitcoin.csv"
    ell_node.write_text(
        "txId,class,time_step\n"
        "230425880,2,1\n"
        "5530458,1,1\n"
        "232022460,unknown,1\n"
        "232438397,2,1\n",
        encoding="utf-8"
    )

    ell_edge = BASE_DIR / "elliptic_txs_edgelist.csv"
    ell_edge.write_text(
        "txId1,txId2\n"
        "230425880,5530458\n"
        "5530458,232022460\n"
        "232022460,232438397\n",
        encoding="utf-8"
    )

    # 7. CICIDS2017
    ids = BASE_DIR / "cicids2017.csv"
    ids.write_text(
        "Flow ID,Source IP,Destination IP,Source Port,Destination Port,Protocol,Flow Duration,Total Fwd Packets,Total Backward Packets,Flow Bytes/s,Label,Timestamp\n"
        "192.168.10.5-104.16.207.165-54865-443-6,192.168.10.5,104.16.207.165,54865,443,6,3,2,0,128000,BENIGN,7/7/2017 8:59\n"
        "192.168.10.8-192.168.10.50-80-49154-6,192.168.10.8,192.168.10.50,80,49154,6,105,1,1,500,DOS_ATTACK_SLOWLORIS,7/7/2017 9:02\n",
        encoding="utf-8"
    )

    # 8. NCRB Crime
    ncrb = BASE_DIR / "ncrb_crime.csv"
    ncrb.write_text(
        "State/UT,District,Year,Crime Head,Cases Registered,Persons Arrested,Persons Convicted\n"
        "Maharashtra,Mumbai,2024,Cyber Financial Fraud,4520,312,185\n"
        "Karnataka,Bengaluru,2024,Phishing and Identity Theft,3890,245,140\n"
        "Delhi,New Delhi,2024,Online Banking Fraud,5120,410,290\n"
        "Telangana,Hyderabad,2024,Crypto Scam,1280,95,42\n",
        encoding="utf-8"
    )

    # 9. OGD India
    ogd = BASE_DIR / "ogd_india.csv"
    ogd.write_text(
        "State,District,Latitude,Longitude\n"
        "Maharashtra,Mumbai,19.0760,72.8777\n"
        "Karnataka,Bengaluru,12.9716,77.5946\n"
        "Delhi,New Delhi,28.6139,77.2090\n"
        "Telangana,Hyderabad,17.3850,78.4867\n",
        encoding="utf-8"
    )

    # 10. Fraud Handbook
    fh = BASE_DIR / "fraud_handbook.csv"
    fh.write_text(
        "TRANSACTION_ID,TX_FRAUD,TX_AMOUNT,TX_DATETIME,CUSTOMER_ID,TERMINAL_ID,TX_FRAUD_SCENARIO\n"
        "0,0,34.50,2024-05-01 00:00:01,C1024,T890,0\n"
        "1,1,1450.00,2024-05-01 00:04:12,C8812,T102,1\n"
        "2,0,12.00,2024-05-01 00:15:33,C3341,T551,0\n",
        encoding="utf-8"
    )

    # 11. Indian Currency Images mock directory structure
    img_dir = BASE_DIR / "indian_currency"
    (img_dir / "genuine" / "500").mkdir(parents=True, exist_ok=True)
    (img_dir / "counterfeit" / "2000").mkdir(parents=True, exist_ok=True)

    # Minimal valid 1x1 PNG image file bytes
    tiny_png = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
        b"\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    (img_dir / "genuine" / "500" / "note_500_01.png").write_bytes(tiny_png)
    (img_dir / "counterfeit" / "2000" / "fake_2000_01.png").write_bytes(tiny_png)

    print(f"Generated 11 sample datasets in '{BASE_DIR}'.")


if __name__ == "__main__":
    generate_samples()
