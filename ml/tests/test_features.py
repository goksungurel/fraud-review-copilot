import pandas as pd

from features import add_email_match_feature, add_time_features, feature_columns


def test_add_time_features_derives_hour_and_day():
    df = pd.DataFrame({"TransactionDT": [0, 3600, 90000]})
    out = add_time_features(df.copy())
    assert out["hour_of_day"].tolist() == [0, 1, 1]
    assert out["day_of_week"].tolist() == [0, 0, 1]


def test_email_match_feature_flags_matching_domains():
    df = pd.DataFrame({
        "P_emaildomain": ["gmail.com", "yahoo.com", None],
        "R_emaildomain": ["gmail.com", "hotmail.com", None],
    })
    out = add_email_match_feature(df.copy())
    assert out["email_domain_match"].tolist() == [1, 0, 1]


def test_feature_columns_excludes_label_and_id_columns():
    df = pd.DataFrame({
        "TransactionID": [1, 2],
        "isFraud": [0, 1],
        "TransactionDT": [0, 100],
        "TransactionAmt": [10.0, 20.0],
    })
    cols = feature_columns(df)
    assert cols == ["TransactionAmt"]
