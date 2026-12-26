# Veri Kurulumu — IEEE-CIS Fraud Detection

1. https://www.kaggle.com/c/ieee-fraud-detection/data adresinde oturum aç ve
   "Join Competition" ile kuralları kabul et (veri yalnızca kurallar kabul edilince indirilebilir).
2. Account sayfasından (https://www.kaggle.com/settings) **Create New API Token** ile `kaggle.json` indir.
3. `kaggle.json` dosyasını `~/.kaggle/kaggle.json` konumuna koy, izinlerini daralt:
   ```bash
   mkdir -p ~/.kaggle
   mv ~/Downloads/kaggle.json ~/.kaggle/kaggle.json
   chmod 600 ~/.kaggle/kaggle.json
   ```
4. Bu dizinden indir:
   ```bash
   pip install kaggle
   kaggle competitions download -c ieee-fraud-detection -p data/
   unzip data/ieee-fraud-detection.zip -d data/
   ```

Beklenen dosyalar: `train_transaction.csv`, `train_identity.csv`, `test_transaction.csv`, `test_identity.csv`.
Bu depoya **commit edilmez** (`.gitignore`'da `data/*.csv`).
